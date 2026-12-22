"""More video game cabinets (household.py registers them): a two-player fighter, a light-gun shooter, a trackball, a small cabaret and a sit-down racer.
Each has its own outline, controls and art, all plain shapes of our own. Parts and sizes are in docs/assets/briefs/appliances-fixtures.md."""

from math import atan2, cos, degrees, pi, sin

from appliance_games import AMBER, BLUE, CYAN, GLOW_RED, GREEN, OAK, RED, SCREEN, WHITE, YELLOW, coin, disc_outline, screen_marks, star, stick
from appliance_kit import BLACK, CHROME, DARK, block, disc, painted, prop, ring, skin
import props_lib

PURPLE = "fabric_pink"
ORANGE = "rust"


def _prism(p, colour, outline, x0, x1):
    """An outline in (y, z) given thickness from x0 to x1."""
    skin(p, [ring("x", x0, outline), ring("x", x1, outline)], colour)


def _shell(p, side, core, half, side_colour, core_colour, layers):
    """Two side panels, their art painted in (layers of (colour, outline) in (y, z)), with a narrower body between them."""
    art = [mark for layer in layers for mark in layer]
    for s in (-1, 1):
        painted(p, side_colour, side, art, lambda u, v, x=s * half: (x, u, v), (s, 0, 0), depth=(-0.028 * s, 0, 0))
    _prism(p, core_colour, core, -half + 0.024, half - 0.024)


def _face(low, high):
    """A face leaning from low (y, z) to high (y, z): returns at(x, along, out) and its tilt in degrees."""
    dy, dz = high[0] - low[0], high[1] - low[1]
    lean = atan2(dy, dz)
    mid = ((low[0] + high[0]) / 2, (low[1] + high[1]) / 2)

    def at(x, along, out):
        return (x, mid[0] + sin(lean) * along - cos(lean) * out, mid[1] + cos(lean) * along + sin(lean) * out)

    return at, -degrees(lean)


def _monitor(p, low, high, width, shapes):
    """A dark bezel and a screen on a leaning face; shapes are (colour, x, y, w, h) on the screen."""
    at, _ = _face(low, high)
    tall = ((high[0] - low[0]) ** 2 + (high[1] - low[1]) ** 2) ** 0.5
    marks = screen_marks([(SCREEN, 0.0, 0.0, width - 0.08, tall - 0.09)] + list(shapes))
    back = tuple(a - b for a, b in zip(at(0, 0, -0.002), at(0, 0, 0.014)))
    painted(p, DARK, screen_marks([(DARK, 0.0, 0.0, width, tall)])[0][1], marks, lambda x, y: at(x, y, 0.014), (0, -1, 0), depth=back)


def _marquee(p, half, y, z0, z1, glow, shapes):
    """A lit sign across the top front, the shapes (colour, outline in (x, z)) painted on its face."""
    face = [(-half + 0.026, z0), (half - 0.026, z0), (half - 0.026, z1), (-half + 0.026, z1)]
    painted(p, glow, face, shapes, lambda x, z: (x, y, z), (0, -1, 0), depth=(0, 0.04, 0))


def _deck(p, colour, half, near, far):
    """A sloped control panel from near (y, z) to far (y, z); returns top(y), its height there, and its lean in degrees."""
    outline = [near, far, (far[0], far[1] - 0.05), (near[0], near[1] - 0.05)]
    _prism(p, colour, outline, -half + 0.022, half - 0.022)
    rise = (far[1] - near[1]) / (far[0] - near[0])

    def top(y):
        return near[1] + (y - near[0]) * rise

    return top, degrees(atan2(far[1] - near[1], far[0] - near[0]))


def _buttons(p, top, lean, spots):
    for x, y, colour in spots:
        p.cyl(colour, (x, y, top(y) + 0.006), 0.021, 0.016, n=8, rot=(lean, 0, 0))


def _front(p, y, z_slot, width=0.24):
    """The coin door with its two lit returns and the slot, on a front face at y."""
    block(p, DARK, (-width / 2, y - 0.018, z_slot - 0.14), (width / 2, y + 0.004, z_slot + 0.18), r=0.012)
    for x in (-width / 4, width / 4):
        p.box(GLOW_RED, (x, y - 0.02, z_slot + 0.12), (0.028, 0.006, 0.05))
    coin(p, 0.0, y - 0.018, z_slot)


def arcade_fighter():
    """Two players side by side: a wide cabinet, an overhanging deck with two sticks and twelve buttons."""
    p = prop("GH_ArcadeUpright_02")
    side = [(-0.34, 0.0), (0.42, 0.0), (0.42, 1.66), (0.34, 1.74), (-0.32, 1.74), (-0.34, 1.52), (-0.16, 1.47), (-0.2, 1.05), (-0.47, 0.97), (-0.47, 0.85),
            (-0.34, 0.74)]
    core = [(-0.3, 0.02), (0.41, 0.02), (0.41, 1.72), (-0.27, 1.72), (-0.27, 1.52), (-0.02, 1.45), (-0.12, 1.02), (-0.34, 0.9), (-0.3, 0.76)]
    _shell(p, side, core, 0.43, RED, BLACK,
           ([(BLACK, [(-0.3, 0.1), (0.38, 0.1), (0.38, 1.6), (0.1, 1.6)])],
                   [(YELLOW, [(-0.22, 0.1), (0.06, 0.62), (-0.02, 0.66), (0.24, 1.2), (0.02, 0.72), (0.12, 0.68), (-0.04, 0.1)]),
                    (WHITE, star(0.2, 0.42, 0.12, 0.05, 8))],
                   [(RED, star(0.2, 0.42, 0.06, 0.025, 8))]))
    _marquee(p, 0.43, -0.3, 1.53, 1.71, AMBER, ((RED, star(-0.2, 1.62, 0.08, 0.04, 8)), (BLUE, star(0.2, 1.62, 0.08, 0.04, 8)),
                                                (BLACK, [(-0.03, 1.55), (0.04, 1.63), (0.0, 1.63), (0.03, 1.7), (-0.04, 1.61), (0.0, 1.61)])))
    _monitor(p, (-0.1177, 1.03), (-0.02, 1.45), 0.74, ((GREEN, -0.22, 0.14, 0.18, 0.025), (AMBER, 0.22, 0.14, 0.18, 0.025), (RED, -0.14, -0.04, 0.07, 0.17),
                                                      (BLUE, 0.14, -0.04, 0.07, 0.17), (WHITE, -0.07, 0.0, 0.08, 0.03), (WHITE, 0.0, 0.02, 0.04, 0.05)))
    top, lean = _deck(p, DARK, 0.43, (-0.46, 0.93), (-0.16, 1.02))
    for x0, colour, role in ((-0.3, RED, "StickL"), (0.08, BLUE, "StickR")):
        stick(p, x0, -0.33, top(-0.33), colour, role)
        _buttons(p, top, lean, [(x0 + 0.1 + 0.055 * k, -0.37 + 0.075 * row, colour if row else YELLOW) for k in range(3) for row in (0, 1)])
    _front(p, -0.3, 0.42, 0.34)
    return p


def _gun(p, x, y, z, colour):
    """A light gun at rest: barrel down in an open holster on the shelf, grip up and toward the player, its cable looping to the cabinet."""
    for dx, dy, w, d in ((-0.028, 0.0, 0.012, 0.066), (0.028, 0.0, 0.012, 0.066), (0.0, -0.028, 0.044, 0.01), (0.0, 0.028, 0.044, 0.01)):
        p.box(DARK, (x + dx, y + dy, z - 0.065), (w, d, 0.09))                                                # the holster's four walls
    p.box(DARK, (x, y, z - 0.105), (0.068, 0.066, 0.012))
    path = ((x, y - 0.11, z + 0.09), (x * 1.3, y - 0.09, z - 0.13), (x * 0.95, y + 0.09, z - 0.19))
    for a, b in zip(path, path[1:]):
        props_lib.rod(p, BLACK, a, b, w=0.012)
    with p.part("GunL" if x < 0 else "GunR", (x, y, z), "slide", "z", 0.08):                                 # lifted out of its holster
        _pistol(p, x, y, z, colour)
        below = tuple(a + (b - a) * 0.4 for a, b in zip(*path[:2]))                                            # the lead that follows it up
        props_lib.rod(p, BLACK, path[0], below, w=0.008)


def _pistol(p, x, y, z, colour):
    p.box(colour, (x, y, z - 0.035), (0.0436, 0.0456, 0.12))                                                    # barrel
    p.box(colour, (x, y, z + 0.052), (0.05, 0.075, 0.062))                                                    # body
    p.box(colour, (x, y - 0.07, z + 0.075), (0.036, 0.09, 0.045), rot=(-22, 0, 0))                            # grip
    p.box(BLACK, (x, y - 0.045, z + 0.04), (0.012, 0.025, 0.03))                                              # trigger


def arcade_shooter():
    """A tall hooded cabinet with two light guns holstered on the front shelf."""
    p = prop("GH_ArcadeUpright_03")
    side = [(-0.3, 0.0), (0.4, 0.0), (0.4, 1.6), (0.28, 1.8), (0.06, 1.86), (-0.22, 1.8), (-0.36, 1.62), (-0.2, 1.57), (-0.14, 1.04), (-0.38, 0.95),
            (-0.38, 0.82), (-0.3, 0.72)]
    core = [(-0.27, 0.02), (0.39, 0.02), (0.39, 1.59), (0.27, 1.78), (-0.2, 1.77), (-0.31, 1.63), (0.0, 1.55), (-0.09, 1.02), (-0.27, 0.92), (-0.27, 0.73)]
    _shell(p, side, core, 0.37, "tractor_green", BLACK,
           ([(BLACK, [(-0.25, 0.08), (0.36, 0.08), (0.36, 0.55), (0.14, 0.42), (0.02, 0.7), (-0.1, 0.38), (-0.25, 0.5)])],
                   [(ORANGE, disc_outline(0.1, 1.28, 0.19, n=12))],
                   [(BLACK, disc_outline(0.1, 1.28, 0.12, n=12))],
                   [(ORANGE, disc_outline(0.1, 1.28, 0.05, n=8)), (WHITE, [(0.08, 1.02), (0.12, 1.02), (0.12, 1.54), (0.08, 1.54)]),
                    (WHITE, [(-0.16, 1.26), (0.36, 1.26), (0.36, 1.3), (-0.16, 1.3)])]))
    _marquee(p, 0.37, -0.27, 1.6, 1.74, ORANGE, ((BLACK, [(-0.3, 1.62), (-0.18, 1.72), (-0.08, 1.63), (0.05, 1.7), (0.16, 1.62), (0.3, 1.71), (0.3, 1.62)]),
                                                 (WHITE, star(0.0, 1.68, 0.045, 0.018)), (RED, disc_outline(-0.22, 1.68, 0.028, n=8))))
    targets = []
    for x, y in ((-0.14, 0.08), (0.12, -0.02), (0.04, 0.13)):
        targets += [(RED, x, y, 0.07, 0.07), (WHITE, x, y, 0.09, 0.012), (WHITE, x, y, 0.012, 0.09)]
    _monitor(p, (-0.0832, 1.06), (-0.0017, 1.54), 0.62, targets + [(GREEN, 0.0, -0.15, 0.48, 0.03), (AMBER, -0.19, 0.17, 0.09, 0.025)])
    top, lean = _deck(p, DARK, 0.37, (-0.37, 0.9), (-0.1, 0.99))
    _buttons(p, top, lean, ((-0.03, -0.3, YELLOW), (0.03, -0.3, WHITE)))
    _gun(p, -0.19, -0.3, top(-0.3) + 0.105, BLUE)
    _gun(p, 0.19, -0.3, top(-0.3) + 0.105, RED)
    _front(p, -0.27, 0.42)
    return p


def arcade_trackball():
    """A raked-back cabinet with a big trackball and a spinner knob."""
    p = prop("GH_ArcadeUpright_04")
    side = [(-0.32, 0.0), (0.3, 0.0), (0.44, 1.3), (0.34, 1.66), (-0.16, 1.66), (-0.26, 1.52), (-0.07, 1.45), (-0.19, 1.02), (-0.44, 0.93), (-0.44, 0.84),
            (-0.26, 0.68)]
    core = [(-0.27, 0.02), (0.28, 0.02), (0.42, 1.3), (0.33, 1.64), (-0.15, 1.64), (-0.21, 1.52), (0.04, 1.43), (-0.1, 1.0), (-0.3, 0.88), (-0.23, 0.69), (-0.27, 0.58)]
    _shell(p, side, core, 0.32, PURPLE, BLACK,
           ([(BLUE, [(-0.24, 0.1), (0.26, 0.1), (0.38, 1.22), (0.18, 0.86), (0.0, 0.94), (-0.24, 0.62)])],
                   [(CYAN, disc_outline(0.06, 0.55, 0.16, n=12)), (YELLOW, star(0.14, 1.34, 0.11, 0.035, 4))],
                   [(WHITE, disc_outline(0.02, 0.59, 0.05, n=8)), (PURPLE, [(-0.18, 0.5), (0.28, 0.62), (0.28, 0.66), (-0.18, 0.54)])]))
    _marquee(p, 0.32, -0.21, 1.48, 1.63, CYAN, ((PURPLE, disc_outline(0.0, 1.555, 0.06)), (YELLOW, [(-0.23, 1.54), (0.23, 1.555), (0.23, 1.57), (-0.23, 1.555)]),
                                                (WHITE, star(-0.18, 1.58, 0.035, 0.012, 4)), (WHITE, star(0.19, 1.52, 0.03, 0.01, 4))))
    _monitor(p, (-0.0902, 1.03), (0.04, 1.43), 0.55, ((CYAN, -0.1, 0.08, 0.05, 0.05), (CYAN, 0.08, 0.12, 0.035, 0.035), (CYAN, 0.13, -0.05, 0.06, 0.06),
                                                   (WHITE, -0.02, -0.11, 0.02, 0.06), (AMBER, -0.02, -0.02, 0.008, 0.06), (GREEN, -0.17, 0.14, 0.08, 0.02)))
    top, lean = _deck(p, DARK, 0.32, (-0.43, 0.9), (-0.14, 0.99))
    disc(p, CHROME, (-0.04, -0.3, top(-0.3) + 0.004), 0.072, 0.014, n=10, axis="z")
    ball = (-0.04, -0.3, top(-0.3) + 0.012)
    with p.part("Trackball", ball, "spin", "x", 360):
        props_lib.ball(p, WHITE, ball, 0.05, n=10, rings=4)
    disc(p, DARK, (-0.2, -0.3, top(-0.3) + 0.006), 0.012, 0.013, n=8, axis="z")                              # a level boss on the slope
    with p.part("Spinner", (-0.2, -0.3, top(-0.3) + 0.013), "spin", "z", 360):
        disc(p, CHROME, (-0.2, -0.3, top(-0.3) + 0.038), 0.035, 0.05, n=10, axis="z")
        disc(p, RED, (-0.2, -0.3, top(-0.3) + 0.065), 0.02, 0.008, n=8, axis="z")
    _buttons(p, top, lean, ((0.11, -0.33, RED), (0.17, -0.3, YELLOW), (0.23, -0.27, GREEN)))
    _front(p, -0.27, 0.4)
    return p


def arcade_cabaret():
    """A small cabaret cabinet: wood sides, a rounded top, one stick and three buttons."""
    p = prop("GH_ArcadeUpright_05")
    side = [(-0.24, 0.0), (0.3, 0.0), (0.3, 1.3), (0.24, 1.4), (0.1, 1.45), (-0.12, 1.43), (-0.21, 1.33), (-0.09, 1.27), (-0.14, 0.95), (-0.31, 0.89),
            (-0.31, 0.79), (-0.24, 0.74)]
    core = [(-0.2, 0.02), (0.29, 0.02), (0.29, 1.3), (0.23, 1.39), (0.1, 1.43), (-0.11, 1.41), (-0.17, 1.33), (0.03, 1.25), (-0.05, 0.92), (-0.2, 0.84)]
    _shell(p, side, core, 0.27, OAK, BLACK,
           ([(ORANGE, [(-0.2, 0.5), (0.27, 0.72), (0.27, 0.86), (-0.2, 0.64)])], [(YELLOW, [(-0.2, 0.55), (0.27, 0.77), (0.27, 0.81), (-0.2, 0.59)])]))
    _marquee(p, 0.27, -0.165, 1.28, 1.39, AMBER, ((ORANGE, disc_outline(-0.11, 1.335, 0.035)), (RED, disc_outline(0.0, 1.335, 0.035)),
                                                  (BLUE, disc_outline(0.11, 1.335, 0.035))))
    _monitor(p, (-0.0403, 0.96), (0.03, 1.25), 0.45, ((GREEN, -0.08, -0.02, 0.05, 0.05), (GREEN, -0.03, -0.02, 0.05, 0.05), (GREEN, 0.02, 0.03, 0.05, 0.05),
                                                     (RED, 0.11, -0.05, 0.035, 0.035), (WHITE, -0.12, 0.08, 0.06, 0.018)))
    top, lean = _deck(p, ORANGE, 0.27, (-0.3, 0.86), (-0.11, 0.93))
    stick(p, -0.12, -0.21, top(-0.21), RED)
    _buttons(p, top, lean, ((0.02, -0.23, YELLOW), (0.09, -0.21, BLUE), (0.16, -0.23, WHITE)))
    _front(p, -0.2, 0.38, 0.18)
    return p


def _wheel(p, y, z, r=0.15, n=10):
    """A steering wheel facing the seat, with three spokes: a part that turns on its column."""

    def at(a, radius, back=0.0):
        return (radius * cos(a), y - back, z + radius * sin(a))

    for k in range(n):
        props_lib.rod(p, BLACK, at(2 * pi * k / n, r), at(2 * pi * (k + 1) / n, r), w=0.034)
    for a in (0.0, pi, 1.5 * pi):
        props_lib.rod(p, CHROME, at(a, 0.0, 0.001), at(a, r, 0.001), w=0.022)          # just in front of the hub's back
    disc(p, RED, (0, y - 0.004, z), 0.042, 0.03, n=10)


def _seat(p):
    block(p, DARK, (-0.14, -0.72, 0.08), (0.14, -0.45, 0.34), r=0.03)
    block(p, RED, (-0.24, -0.82, 0.33), (0.24, -0.34, 0.45), r=0.05, bev=0.015)
    back = [(-0.84, 0.4), (-0.73, 0.4), (-0.84, 1.12), (-0.93, 1.1)]
    _prism(p, RED, back, -0.22, 0.22)
    _prism(p, WHITE, [(-0.76, 0.46), (-0.722, 0.46), (-0.817, 1.08), (-0.855, 1.08)], -0.05, 0.05)
    for s in (-1, 1):
        _prism(p, BLACK, [(-0.86, 0.4), (-0.66, 0.4), (-0.79, 1.02), (-0.92, 1.0)], s * 0.205, s * 0.265)
    p.slot("Seat_1", (0.0, -0.58, 0.46), (0.42, 0.42, 0.6))


def arcade_racer():
    """A sit-down racing cabinet: bucket seat, wheel, two pedals, a gear shifter and a wide screen."""
    p = prop("GH_ArcadeRacer_01")
    block(p, BLACK, (-0.415, -0.95, 0.0), (0.415, 0.3, 0.08), r=0.03, axis="z")
    _seat(p)
    side = [(0.06, 0.0), (0.72, 0.0), (0.72, 1.5), (0.6, 1.68), (0.14, 1.68), (0.06, 1.54), (0.28, 1.46), (0.18, 0.98), (0.02, 0.9), (0.06, 0.6)]
    core = [(0.1, 0.02), (0.71, 0.02), (0.71, 1.49), (0.59, 1.66), (0.15, 1.66), (0.1, 1.55), (0.38, 1.44), (0.27, 0.96), (0.08, 0.88), (0.1, 0.6)]
    _shell(p, side, core, 0.4, BLUE, BLACK,
           ([(WHITE, [(0.1, 0.2), (0.68, 0.62), (0.68, 0.86), (0.1, 0.44)])],
                  [(RED, [(0.1, 0.27), (0.68, 0.69), (0.68, 0.79), (0.1, 0.37)]), (YELLOW, disc_outline(0.5, 1.2, 0.15, n=12))],
                  [(BLACK, disc_outline(0.5, 1.2, 0.07, n=10))]))
    checks = [(WHITE if (k % 2) else RED, [(-0.36 + 0.09 * k, 1.56), (-0.27 + 0.09 * k, 1.56), (-0.27 + 0.09 * k, 1.63), (-0.36 + 0.09 * k, 1.63)])
              for k in range(8)]
    _marquee(p, 0.4, 0.1, 1.55, 1.65, AMBER, checks)
    road = [(GREEN, -0.22, -0.1, 0.2, 0.14), (GREEN, 0.22, -0.1, 0.2, 0.14), (CYAN, 0.0, 0.11, 0.62, 0.14), (WHITE, 0.0, -0.13, 0.02, 0.06),
            (WHITE, 0.0, -0.03, 0.012, 0.04), (RED, 0.03, -0.11, 0.1, 0.045)]
    _monitor(p, (0.2838, 1.02), (0.3823, 1.45), 0.72, road)
    deck = [(0.0, 0.83), (0.2, 0.95), (0.2, 0.86), (0.04, 0.77)]
    _prism(p, DARK, deck, -0.378, 0.378)
    disc(p, DARK, (0, -0.00425, 0.89), 0.03, 0.1285, n=8, axis="y")                                    # the column, to the hub
    with p.part("Wheel", (0, -0.08, 0.9), "hinge", "y", 90):
        _wheel(p, -0.08, 0.9)
    for role, x, width in (("PedalL", -0.12, 0.09), ("PedalR", 0.1, 0.07)):
        with p.part(role, (x, 0.087, 0.116), "hinge", "x", -8):
            p.box(CHROME, (x, 0.035, 0.2), (width, 0.03, 0.14), rot=(-25, 0, 0))
            props_lib.rod(p, DARK, (x, 0.04, 0.19), (x, 0.087, 0.116), w=0.025)
            disc(p, DARK, (x, 0.087, 0.116), 0.0124, 0.025, n=10, axis="x")                                  # its knuckle, on the pivot
    block(p, DARK, (0.27, -0.08, 0.5), (0.39, 0.1, 0.78), r=0.02)
    with p.part("Shifter", (0.33, -0.045, 0.79), "hinge", "x", 20):
        disc(p, DARK, (0.33, -0.045, 0.79), 0.0095, 0.022, n=10, axis="x")
        props_lib.rod(p, CHROME, (0.33, -0.045, 0.791), (0.33, -0.07, 0.91), w=0.022)
        props_lib.ball(p, BLACK, (0.33, -0.07, 0.93), 0.038, n=8, rings=3)
    coin(p, -0.26, 0.095, 0.7)
    return p
