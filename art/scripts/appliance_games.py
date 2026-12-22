"""The game machines (household.py registers them): a bubbler jukebox, an upright and a cocktail video game, and a pinball table.
Bright art in plain shapes: no words, logos or anyone's characters. Parts and sizes are in docs/assets/briefs/appliances-fixtures.md."""

from math import atan2, cos, degrees, pi, radians, sin

from appliance_kit import BLACK, CHROME, DARK, block, disc, facet, frame, painted, prop, ring, rrect, shell, skin
import props_lib

RED = "cloth_red"
BLUE = "label_blue"
YELLOW = "paint_yellow"
WHITE = "paint_white"
GREEN = "glow_green"
AMBER = "glow_amber"
CYAN = "glow_cyan"
GLOW_RED = "glow_red"
WALNUT = "wood_dark"
OAK = "wood_light"
SCREEN = "screen"
COIN = "CoinSlot"


def coin(p, x, y, z):
    """A coin plate on a front face at y, its slot, and the marker a game puts the coin at."""
    block(p, CHROME, (x - 0.035, y - 0.012, z - 0.05), (x + 0.035, y, z + 0.05), r=0.008, bev=0.003)
    p.box(BLACK, (x, y - 0.0125, z + 0.012), (0.008, 0.003, 0.04))
    p.slot(COIN, (x, y - 0.02, z), (0.03, 0.02, 0.05))


def star(cx, cy, outer, inner, points=5):
    out = []
    for k in range(2 * points):
        r = outer if k % 2 == 0 else inner
        a = pi / 2 + pi * k / points
        out.append((cx + r * cos(a), cy + r * sin(a)))
    return out


def disc_outline(cx, cy, r, n=10):
    return [(cx + r * cos(2 * pi * k / n), cy + r * sin(2 * pi * k / n)) for k in range(n)]


# ===== Jukebox ====================================================================================================
def _arch(half, z0, spring, n=8):
    """An arched outline in (x, z): flat bottom, straight sides, then a half circle as wide as the sides."""
    return [(-half, z0), (half, z0), *[(half * cos(pi * k / n), spring + half * sin(pi * k / n)) for k in range(n + 1)]]


def _tube(p, colour, half, z0, spring, y, radius, n=8, sides=6):
    """A thick tube up one side, over the arch and down the other, in (x, z) at depth y."""
    path = [(-half, z0, pi), (-half, spring, pi)]
    path += [(half * cos(pi - pi * k / n), spring + half * sin(pi - pi * k / n), pi - pi * k / n) for k in range(1, n)]
    path += [(half, spring, 0.0), (half, z0, 0.0)]
    rings = []
    for x, z, a in path:
        rings.append([(x + radius * cos(t) * cos(a), y + radius * sin(t), z + radius * cos(t) * sin(a))
                      for t in (2 * pi * s / sides for s in range(sides))])
    skin(p, rings, colour)


def _record(p, x, y, z, radius, label):
    painted(p, BLACK, disc_outline(x, y, radius, n=8), ((label, disc_outline(x, y, radius * 0.34, n=8)),), lambda u, v: (u, v, z), (0, 0, 1), depth=(0, 0, -0.007))


def _changer(p):
    """What shows behind the dome: the stack of records, the turntable with one playing, its arm and a fan of sleeves behind."""
    p.box(CHROME, (0, -0.14, 0.9575), (0.46, 0.19, 0.02))
    for k in range(3):                                                                      # the stack
        disc(p, BLACK if k % 2 else DARK, (-0.115, -0.13, 0.98 + 0.028 * k), 0.085, 0.018, n=10, axis="z")
    painted(p, BLACK, disc_outline(-0.115, -0.13, 0.085, n=10), ((YELLOW, disc_outline(-0.115, -0.13, 0.03, n=8)),), lambda u, v: (u, v, 1.073), (0, 0, 1),
            depth=(0, 0, -0.018))                                                           # the top record, its label in its face
    disc(p, CHROME, (0.09, -0.14, 0.982), 0.098, 0.036, n=8, axis="z")                     # turntable
    _record(p, 0.09, -0.14, 1.0055, 0.09, RED)
    props_lib.rod(p, WHITE, (0.19, -0.075, 1.075), (0.11, -0.17, 1.026), w=0.014)
    disc(p, CHROME, (0.19, -0.075, 1.02), 0.012, 0.13, n=6, axis="z")
    for k, colour in enumerate((RED, YELLOW, BLUE, WHITE, RED)):
        a = radians(30 + 30 * k)
        props_lib.rod(p, colour, (0.0, -0.058, 1.08), (0.19 * cos(a), -0.058, 1.08 + 0.19 * sin(a)), w=0.035, h=0.008)


def _dome(p):
    """The clear bulging window in front of the changer: single panes."""
    outer = _arch(0.232, 0.965, 1.08)
    mid = [(x * 0.88, 1.08 + (z - 1.08) * 0.88) for x, z in outer]
    a = [(x, -0.262, z) for x, z in outer]
    b = [(x, -0.303, z) for x, z in mid]
    for k in range(len(a)):
        j = (k + 1) % len(a)
        x, z = (outer[k][0] + outer[j][0]) / 2, (outer[k][1] + outer[j][1]) / 2 - 1.08
        facet(p, "clear_glass", [a[k], a[j], b[j], b[k]], (x, -0.3, z))
    facet(p, "clear_glass", b, (0, -1, 0))


def _cards(p):
    """The sloping title cards over a row of buttons."""
    slope = [(-0.248, 0.945), (-0.335, 0.8), (-0.335, 0.755), (-0.248, 0.755)]
    skin(p, [ring("x", x, slope) for x in (-0.262, 0.262)], CHROME)
    marks = []
    for row in range(2):
        t = 0.3 + 0.42 * row
        for k in range(4):
            x = -0.165 + 0.11 * k
            marks += [(WHITE, _rect(x, t, 0.075, 0.27)), (RED if (k + row) % 2 else BLUE, _rect(x, t, 0.045, 0.08))]
    painted(p, CHROME, _rect(0.0, 0.5, 0.5, 0.96), marks, lambda x, t: (x, -0.335 + 0.087 * t - 0.001, 0.8 + 0.145 * t), (0, -1, 0.6))
    for k in range(6):
        p.box(RED if k % 2 else WHITE, (-0.175 + 0.07 * k, -0.34, 0.777), (0.03, 0.012, 0.03))


def _tube_arc(p, colour, r, z0, y):
    """A flat chrome hoop across the fan grille."""
    points = [(r * cos(radians(a)), z0 + r * sin(radians(a))) for a in (40, 73, 107, 140)]
    for (x0, a0), (x1, a1) in zip(points, points[1:]):
        props_lib.rod(p, colour, (x0, y, a0), (x1, y, a1), w=0.013, h=0.012)


def _grille(p):
    block(p, "fabric_mustard", (-0.25, -0.262, 0.13), (0.25, -0.248, 0.74), r=0.09, bev=0.004)
    for k in range(-3, 4):
        a = radians(90 + 16.0 * k)
        reach = min(0.55, 0.235 / max(abs(cos(a)), 0.01))
        props_lib.rod(p, CHROME, (0.0, -0.273, 0.165), (reach * cos(a), -0.273, 0.165 + reach * sin(a)), w=0.017, h=0.014)
    for r in (0.2, 0.37):
        _tube_arc(p, CHROME, r, 0.165, -0.275)
    disc(p, CHROME, (0, -0.278, 0.19), 0.065, 0.02, n=8)
    disc(p, GLOW_RED, (0, -0.291, 0.19), 0.033, 0.008, n=6)


def jukebox():
    """A 1940s bubbler: a full round arch of glowing tubes, the record changer under a dome, title cards over buttons, a fan grille."""
    p = prop("GH_Jukebox_01")
    shell(p, WALNUT, DARK, _arch(0.375, 0.07, 1.08), _arch(0.232, 0.965, 1.08), -0.25, 0.341, -0.05, bev=0.015)
    block(p, BLACK, (-0.42, -0.31, 0.0), (0.42, 0.341, 0.08), r=0.03, axis="z")
    _tube(p, AMBER, 0.373, 0.085, 1.08, -0.275, 0.047)
    _tube(p, GLOW_RED, 0.3, 0.085, 1.08, -0.272, 0.028)
    _tube(p, GREEN, 0.252, 0.93, 1.08, -0.262, 0.018)
    for x in (-0.373, 0.373):                                                               # chrome collars and the shoulder caps
        for z in (0.11, 0.5):
            disc(p, CHROME, (x, -0.275, z), 0.053, 0.045, n=6, axis="z")
        block(p, CHROME, (x - 0.047, -0.338, 1.02), (x + 0.047, -0.225, 1.12), r=0.025, bev=0.01)
        p.box(GLOW_RED, (x, -0.339, 1.07), (0.04, 0.004, 0.055))
    block(p, CHROME, (-0.06, -0.33, 1.41), (0.06, -0.24, 1.5), r=0.03, bev=0.01)            # crown
    _changer(p)
    _dome(p)
    frame(p, CHROME, _arch(0.245, 0.945, 1.08), _arch(0.228, 0.962, 1.08), "y", -0.268, -0.248, bev=0.004)
    _cards(p)
    _grille(p)
    coin(p, 0.19, -0.262, 0.68)
    return p


# ===== Video games ================================================================================================
def stick(p, x, y, z, colour=RED, role="Stick"):
    """A joystick: the shaft and its knob are a part that tilts on the base plate."""
    disc(p, DARK, (x, y, z + 0.004), 0.024, 0.008, n=8, axis="z")
    with p.part(role, (x, y, z + 0.009), "hinge", "x", 18):
        skin(p, [ring("z", z + h, [(x + r * cos(pi * k / 3), y + r * sin(pi * k / 3)) for k in range(6)])
                 for h, r in ((0.0085, 0.0008), (0.0145, 0.007), (0.063, 0.007))], CHROME)    # pointed at the foot, so it tilts clear
        props_lib.ball(p, colour, (x, y, z + 0.066), 0.022, n=8, rings=3)


# a little game on a screen: (x, y, width, height, colour) in the screen's own plane
MAZE = ((-0.12, 0.11, 0.12, 0.014, BLUE), (0.12, 0.11, 0.12, 0.014, BLUE), (0.0, 0.0, 0.26, 0.014, BLUE), (-0.17, -0.06, 0.014, 0.11, BLUE),
        (0.17, -0.06, 0.014, 0.11, BLUE), (0.0, -0.12, 0.16, 0.014, BLUE), (-0.07, 0.06, 0.016, 0.016, WHITE), (0.0, 0.06, 0.016, 0.016, WHITE),
        (0.07, 0.06, 0.016, 0.016, WHITE), (0.07, -0.06, 0.04, 0.04, AMBER), (-0.08, -0.06, 0.036, 0.04, GLOW_RED), (0.02, 0.135, 0.036, 0.03, GREEN))


def _rect(x, y, width, height):
    return [(x - width / 2, y - height / 2), (x + width / 2, y - height / 2), (x + width / 2, y + height / 2), (x - width / 2, y + height / 2)]


def _side_panel(p, side, x):
    """One side of the upright, its art painted in: a field, a planet, a star and two speed stripes."""
    art = ((BLUE, [(-0.22, 0.08), (0.37, 0.08), (0.37, 1.66), (-0.18, 1.66), (-0.18, 1.5), (-0.07, 1.46), (-0.22, 0.95), (-0.34, 0.88)]),
           (RED, [(-0.22, 0.2), (0.37, 0.72), (0.37, 0.9), (-0.22, 0.38)]), (YELLOW, disc_outline(0.1, 1.34, 0.17, n=12)),
           (YELLOW, [(-0.22, 0.43), (0.37, 0.95), (0.37, 1.04), (-0.22, 0.52)]), (WHITE, star(0.12, 0.42, 0.13, 0.055)),
           (RED, disc_outline(0.1, 1.34, 0.08)))
    out = 1 if x > 0 else -1
    painted(p, BLACK, side, art, lambda u, v: (x, u, v), (out, 0, 0), depth=(-0.028 * out, 0, 0))


def _marquee(p):
    shapes = [(BLUE, _rect(0.0, 1.645, 0.56, 0.12))]
    shapes += [(YELLOW, star(x, 1.645, 0.055, 0.025)) for x in (-0.17, 0.17)]
    shapes += [(RED, disc_outline(0.0, 1.645, 0.052)), (WHITE, disc_outline(0.0, 1.645, 0.025, n=8))]
    painted(p, AMBER, _rect(0.0, 1.645, 0.6, 0.16), shapes, lambda x, z: (x, -0.245, z), (0, -1, 0), depth=(0, 0.04, 0))


def screen_marks(blocks):
    """(colour, x, y, width, height) blocks on a screen as paint marks."""
    return [(colour, _rect(x, y, width, height)) for colour, x, y, width, height in blocks]


def _screen(p):
    """The bezel and screen leaning back between the sides."""
    slope = atan2(0.14, 0.56)

    def on_face(x, along, out):
        return (x, -0.07 - cos(slope) * out + sin(slope) * along, 1.21 + sin(slope) * out + cos(slope) * along)

    marks = screen_marks([(c, x, y + 0.02, w, h) for x, y, w, h, c in MAZE])
    marks += screen_marks([(RED, -0.245, 0.0, 0.035, 0.46), (YELLOW, 0.245, 0.0, 0.035, 0.46)])
    marks.append((SCREEN, _rect(0.0, 0.02, 0.45, 0.38)))
    marks = marks[-1:] + marks[:-1]
    back = tuple(a - b for a, b in zip(on_face(0, 0, -0.002), on_face(0, 0, 0.014)))
    painted(p, DARK, _rect(0.0, 0.0, 0.59, 0.55), marks, lambda x, along: on_face(x, along, 0.014), (0, -1, 0), depth=back)


def arcade_upright():
    """The notched cabinet: overhanging lit marquee, a screen set back between the sides, a sloped panel with a stick and six buttons."""
    p = prop("GH_ArcadeUpright_01")
    side = [(-0.34, 0.0), (0.42, 0.0), (0.42, 1.68), (0.36, 1.75), (-0.22, 1.75), (-0.27, 1.71), (-0.27, 1.55), (-0.14, 1.49), (-0.2, 1.2),
            (-0.29, 0.99), (-0.4, 0.94), (-0.423, 0.9), (-0.423, 0.83), (-0.3, 0.76), (-0.3, 0.12)]
    for x in (-0.323, 0.323):
        _side_panel(p, side, x)
    core = [(-0.27, 0.02), (0.41, 0.02), (0.41, 1.74), (-0.21, 1.74), (-0.21, 1.53), (0.0, 1.49), (-0.14, 0.93), (-0.3, 0.83), (-0.27, 0.8)]
    skin(p, [ring("x", x, core) for x in (-0.3, 0.3)], BLACK)
    _marquee(p)
    _screen(p)
    deck = [(-0.415, 0.895), (-0.155, 0.96), (-0.155, 0.91), (-0.415, 0.845)]                # sloped control panel
    skin(p, [ring("x", x, deck) for x in (-0.295, 0.295)], RED)
    lean = degrees(atan2(0.065, 0.26))

    def top(y):
        return 0.895 + (y + 0.415) * 0.25

    stick(p, -0.17, -0.3, top(-0.3))
    for k in range(3):
        for row, colour in enumerate((YELLOW, BLUE)):
            x, y = 0.01 + 0.075 * k + 0.012 * row, -0.345 + 0.085 * row
            p.cyl(colour, (x, y, top(y) + 0.006), 0.022, 0.016, n=8, rot=(lean, 0, 0))
    block(p, DARK, (-0.14, -0.29, 0.28), (0.14, -0.268, 0.62), r=0.012)                      # coin door
    for x in (-0.065, 0.065):
        p.box(GLOW_RED, (x, -0.292, 0.54), (0.032, 0.006, 0.055))
    coin(p, 0.0, -0.29, 0.4)
    block(p, CHROME, (-0.27, -0.278, 0.05), (0.27, -0.262, 0.14), r=0.012)                   # kick plate
    return p


def arcade_cocktail():
    """A sit-down table: wooden cabinet on a splayed base, the screen sunk under a glass top, controls at both short ends."""
    p = prop("GH_ArcadeCocktail_01")
    block(p, OAK, (-0.3, -0.215, 0.2), (0.3, 0.215, 0.69), r=0.03, axis="z")
    for sx in (-1, 1):
        for sy in (-1, 1):
            props_lib.rod(p, WALNUT, (sx * 0.355, sy * 0.232, 0.028), (sx * 0.27, sy * 0.18, 0.25), w=0.065)
            disc(p, BLACK, (sx * 0.36, sy * 0.233, 0.014), 0.035, 0.028, n=8, axis="z")
    block(p, WALNUT, (-0.29, -0.19, 0.11), (0.29, 0.19, 0.16), r=0.03, axis="z")
    frame(p, WALNUT, rrect(-0.36, 0.36, -0.265, 0.265, 0.05), rrect(-0.245, 0.245, -0.18, 0.18, 0.015), "z", 0.746, 0.68, bev=0.014)
    painted(p, SCREEN, _rect(0.0, 0.0, 0.5, 0.37), screen_marks([(c, x * 1.1, y * 1.05, w, h) for x, y, w, h, c in MAZE]),
            lambda x, y: (x, y, 0.722), (0, 0, 1), depth=(0, 0, -0.034))
    facet(p, "clear_glass", [(x, y, 0.752) for x, y in rrect(-0.33, 0.33, -0.235, 0.235, 0.03)], (0, 0, 1))
    for x, y in ((-0.305, -0.21), (0.305, -0.21), (-0.305, 0.21), (0.305, 0.21)):
        disc(p, CHROME, (x, y, 0.749), 0.015, 0.012, n=6, axis="z")
    for s in (-1, 1):                                                                       # one player at each short end
        block(p, BLACK, (s * 0.405 - 0.055, -0.17, 0.69), (s * 0.405 + 0.055, 0.17, 0.752), r=0.025, axis="z")
        p.box(RED, (s * 0.405, 0.0, 0.688), (0.112, 0.3, 0.014))
        stick(p, s * 0.42, -0.08 * s, 0.752, role="StickL" if s < 0 else "StickR")
        for y, colour in ((0.035, YELLOW), (0.105, BLUE)):
            disc(p, colour, (s * 0.41, y * s, 0.758), 0.022, 0.016, n=8, axis="z")
    for y in (-0.217, 0.217):
        p.box(RED, (0, y, 0.6), (0.54, 0.006, 0.05))
        p.box(YELLOW, (0, y, 0.54), (0.54, 0.006, 0.035))
    block(p, DARK, (-0.1, -0.232, 0.23), (0.1, -0.21, 0.48), r=0.012)
    for x in (-0.05, 0.05):
        p.box(GLOW_RED, (x, -0.234, 0.42), (0.028, 0.006, 0.05))
    coin(p, 0.0, -0.232, 0.31)
    return p
