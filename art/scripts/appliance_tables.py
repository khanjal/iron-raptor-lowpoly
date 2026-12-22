"""Arcade tables and lanes (household.py registers them): air hockey, a claw machine and skee-ball, with our own plain art.
Parts and sizes are in docs/assets/briefs/appliances-fixtures.md."""

from math import cos, pi, sin

from appliance_games import AMBER, BLUE, CYAN, GLOW_RED, GREEN, OAK, RED, WALNUT, WHITE, YELLOW, coin, disc_outline, star, stick
from appliance_kit import BLACK, CHROME, DARK, barrel, block, disc, facet, frame, knuckles, prop, ring, rrect, skin
import props_lib

PURPLE = "fabric_pink"
ORANGE = "rust"
GLASS = "clear_glass"
SEGMENTS = {"a": (0.0, 0.04, 0.03, 0.01), "b": (0.02, 0.02, 0.01, 0.03), "c": (0.02, -0.02, 0.01, 0.03), "d": (0.0, -0.04, 0.03, 0.01),
            "e": (-0.02, -0.02, 0.01, 0.03), "f": (-0.02, 0.02, 0.01, 0.03), "g": (0.0, 0.0, 0.03, 0.01)}
DIGITS = {"0": "abcdef", "2": "abged", "3": "abgcd", "5": "afgcd", "7": "abc"}


def _digits(p, text, place):
    """Lit seven-segment figures; place(u, v, width, height) returns a box's centre and size on the display's face."""
    for k, char in enumerate(text):
        for seg in DIGITS[char]:
            u, v, w, h = SEGMENTS[seg]
            p.box(GLOW_RED, *place(u + 0.07 * (k - (len(text) - 1) / 2), v, w, h))


# ===== Air hockey =================================================================================================
def _marking(p, colour, x0, y0, x1, y1, z=0.7995):
    facet(p, colour, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1))


def _circle(p, colour, cx, cy, r, z, width=0.022, n=16, arc=(0.0, 2 * pi)):
    for k in range(n):
        a, b = arc[0] + (arc[1] - arc[0]) * k / n, arc[0] + (arc[1] - arc[0]) * (k + 1) / n
        pts = [(cx + radius * cos(t), cy + radius * sin(t), z) for radius, t in ((r, a), (r, b), (r - width, b), (r - width, a))]
        facet(p, colour, pts, (0, 0, 1))


def _surface(p):
    block(p, "enamel_white", (-1.02, -0.52, 0.74), (1.02, 0.52, 0.7985), r=0.01, bev=0.002, axis="z")
    _marking(p, RED, -0.012, -0.5, 0.012, 0.5)
    _circle(p, RED, 0.0, 0.0, 0.18, 0.7992)
    for s in (-1, 1):
        _marking(p, BLUE, s * 0.45 - 0.012, -0.5, s * 0.45 + 0.012, 0.5)
        _circle(p, BLUE, s * 1.008, 0.0, 0.22, 0.799, n=7, arc=(s * pi / 2, s * pi / 2 + pi))        # the goal crease
    for i in range(12):
        for j in range(5):
            x, y = -0.9 + 0.164 * i, -0.38 + 0.19 * j
            _marking(p, "metal_galv", x - 0.006, y - 0.006, x + 0.006, y + 0.006, 0.7998)


def _rails(p):
    """Raised rails round the field, open in the middle of each short end where the goal slot is."""
    for s in (-1, 1):
        block(p, BLUE, (-1.12, s * 0.51, 0.76), (1.12, s * 0.6, 0.855), r=0.03, axis="x", bev=0.008)
        for t in (-1, 1):
            block(p, BLUE, (s * 1.01, t * 0.17, 0.761), (s * 1.119, t * 0.511, 0.854), r=0.02, bev=0.008)
        block(p, BLACK, (s * 1.02, -0.17, 0.7), (s * 1.09, 0.17, 0.77), r=0.008)
        p.box(CHROME, (s * 1.112, 0, 0.848), (0.02, 0.35, 0.018))


def _mallet(p, role, x, y, colour):
    with p.part(role, (x, y, 0.8), "slide", "x", 0.2):
        disc(p, colour, (x, y, 0.8175), 0.065, 0.034, n=12, axis="z")
        disc(p, colour, (x, y, 0.86), 0.025, 0.052, n=8, axis="z")
        disc(p, BLACK, (x, y, 0.8895), 0.032, 0.008, n=8, axis="z")


def _scoreboard(p):
    for s in (-1, 1):
        props_lib.rod(p, CHROME, (0, s * 0.57, 0.85), (0, s * 0.57, 1.25), w=0.045)
    block(p, DARK, (-0.06, -0.62, 1.22), (0.06, 0.62, 1.4), r=0.03, axis="y")
    for s, text in ((-1, "03"), (1, "02")):
        p.box(BLACK, (s * 0.063, 0, 1.31), (0.012, 0.3, 0.13))
        _digits(p, text, lambda u, v, w, h, s=s: ((s * 0.071, s * u, 1.31 + v), (0.006, w, h)))
    for s in (-1, 1):
        for y, colour in ((-0.42, AMBER), (0.42, CYAN)):
            p.box(colour, (s * 0.062, y, 1.31), (0.01, 0.22, 0.06))


def air_hockey():
    """A long table with a holed white field, rounded blue rails, a goal slot at each end, two mallets, a puck and a score bar."""
    p = prop("GH_AirHockey_01")
    _surface(p)
    _rails(p)
    block(p, BLACK, (-1.08, -0.57, 0.55), (1.08, 0.57, 0.745), r=0.04, bev=0.015)
    for s in (-1, 1):
        p.box(YELLOW, (0, s * 0.573, 0.65), (1.9, 0.01, 0.05))
        p.box(RED, (0, s * 0.573, 0.6), (1.9, 0.01, 0.03))
        for t in (-1, 1):
            p.box(DARK, (s * 0.93, t * 0.45, 0.31), (0.14, 0.14, 0.5), taper=1.25)
            disc(p, CHROME, (s * 0.93, t * 0.45, 0.03), 0.05, 0.06, n=8, axis="z")
    _mallet(p, "MalletL", -0.72, -0.1, RED)
    _mallet(p, "MalletR", 0.72, 0.14, GREEN)
    with p.part("Puck", (0.28, -0.2, 0.799), "slide", "x", 0.3):
        disc(p, ORANGE, (0.28, -0.2, 0.804), 0.042, 0.007, n=12, axis="z")
    _scoreboard(p)
    coin(p, 0.7, -0.578, 0.63)
    p.slot("Puck", (0.0, 0.0, 0.799), (0.09, 0.09, 0.03))
    for k, s in enumerate((-1, 1)):
        p.slot(f"Player_{k + 1}", (s * 1.4, 0.0, 0.0), (0.4, 0.5, 1.7))
    return p


# ===== Claw machine ===============================================================================================
def _bear(p, x, y, z, colour):
    props_lib.ball(p, colour, (x, y, z), 0.062, n=6, rings=2)
    props_lib.ball(p, colour, (x, y - 0.012, z + 0.085), 0.047, n=6, rings=2)
    for s in (-1, 1):
        p.box(colour, (x + s * 0.034, y - 0.01, z + 0.128), (0.028, 0.02, 0.028), rot=(0, s * 30, 0))
        p.box(colour, (x + s * 0.05, y - 0.045, z - 0.01), (0.034, 0.055, 0.034), rot=(0, 0, s * 25))
    p.box(BLACK, (x, y - 0.06, z + 0.085), (0.016, 0.006, 0.014))


HOME = (-0.22, -0.27)            # the claw's resting place, over the chute


def _prizes(p):
    """A loose pile on the chamber floor, clear of the chute in the front left corner."""
    for x, y, z, colour in ((0.2, 0.24, 0.947, ORANGE), (-0.2, 0.22, 0.947, PURPLE), (0.22, -0.12, 0.947, "wood_light"), (0.02, 0.08, 0.947, CYAN)):
        _bear(p, x, y, z, colour)
    for x, y, z, colour in ((0.0, 0.25, 0.95, RED), (-0.24, 0.07, 0.95, YELLOW), (0.14, 0.09, 0.95, GREEN), (-0.1, 0.09, 0.95, BLUE),
                            (0.08, -0.22, 0.95, YELLOW), (0.26, -0.27, 0.95, RED),
                            (0.12, 0.2, 1.04, RED), (-0.11, 0.2, 1.04, GREEN)):
        props_lib.ball(p, colour, (x, y, z), 0.065, n=6, rings=2)
    for x, y, z, colour, turn in ((-0.02, -0.08, 0.93, ORANGE, 30), (-0.13, -0.02, 0.93, WHITE, 60), (0.17, -0.2, 1.02, CYAN, 15)):
        p.box(colour, (x, y, z), (0.09, 0.09, 0.09), rot=(20, 15, turn))
    for x, y, z, colour in ((0.06, 0.0, 0.995, YELLOW), (-0.19, 0.16, 1.07, ORANGE)):
        outline = star(x, z, 0.07, 0.033)
        skin(p, [ring("y", y - 0.018, outline), ring("y", y + 0.018, outline)], colour)


def _prong(p, k, hx, hy):
    """One of the claw's four prongs, hinged in a cheek on the hub; opening swings its tip outward."""
    out_x, out_y, axis, turn = (((1, 0, "y", -30), (0, 1, "x", 30), (-1, 0, "y", 30), (0, -1, "x", -30)))[k]
    def at(r, z, side=0.0):
        return (hx + out_x * r - out_y * side, hy + out_y * r + out_x * side, z)
    pivot = at(0.042, 1.35)
    p.box(CHROME, at(0.0365, 1.35, 0.0115 if out_x else 0.009), (0.023 if out_x else 0.004, 0.004 if out_x else 0.023, 0.014))      # the hub's half of the hinge
    with p.part(f"Prong{k + 1}", pivot, "hinge", axis, turn, on="Claw"):
        for a, b in (((0.042, 1.35), (0.085, 1.30)), ((0.085, 1.30), (0.055, 1.25))):
            props_lib.rod(p, CHROME, at(*a), at(*b), w=0.012)


def _claw(p):
    """A gantry: the carriage runs front to back on two side rails, the trolley runs across on the carriage, and from it hang the cable and
    the claw. Home is over the chute; the cable's top stays up in the hollow header."""
    hx, hy = HOME
    for s in (-1, 1):
        props_lib.rod(p, CHROME, (s * 0.355, -0.39, 1.545), (s * 0.355, 0.39, 1.545), w=0.016)
    with p.part("Carriage", (hx, hy, 1.561), "slide", "y", 0.53):
        for s in (-1, 1):
            p.box(RED, (s * 0.355, hy, 1.5615), (0.03, 0.08, 0.016))
            props_lib.rod(p, CHROME, (-0.342, hy + s * 0.028, 1.561), (0.342, hy + s * 0.028, 1.561), w=0.016)
    with p.part("Trolley", (hx, hy, 1.578), "slide", "x", 0.48, on="Carriage"):
        hole = rrect(hx - 0.017, hx + 0.017, hy - 0.017, hy + 0.017, 0.008, seg=1)
        frame(p, RED, rrect(hx - 0.06, hx + 0.06, hy - 0.055, hy + 0.055, 0.015, seg=1), hole, "z", 1.586, 1.5695, bev=0.004)
    with p.part("Claw", (hx, hy, 1.45), "slide", "z", -0.3, on="Trolley"):
        disc(p, BLACK, (hx, hy, 1.622), 0.007, 0.5, n=6, axis="z")
        disc(p, CHROME, (hx, hy, 1.363), 0.0295, 0.05, n=8, axis="z")
        for k in range(4):
            _prong(p, k, hx, hy)


def _claw_base(p):
    """The lower cabinet, hollow behind the flap, and the chamber floor with the chute's hole in the front left corner."""
    block(p, PURPLE, (-0.4, -0.12, 0.06), (0.4, 0.45, 0.85), r=0.02, axis="z")
    block(p, PURPLE, (-0.059, -0.449, 0.06), (0.4, -0.118, 0.85), r=0.02, axis="z")
    block(p, PURPLE, (-0.4, -0.45, 0.06), (-0.34, -0.119, 0.85), r=0.015, axis="z")
    p.box(PURPLE, (-0.2, -0.435, 0.2), (0.29, 0.028, 0.278))
    p.box(PURPLE, (-0.2, -0.435, 0.7135), (0.29, 0.028, 0.271))
    p.box(DARK, (-0.2, -0.27, 0.35), (0.285, 0.31, 0.03), rot=(14, 0, 0))                                   # the chute's floor
    p.box(BLACK, (0, 0, 0.03), (0.76, 0.86, 0.06))
    for lo, hi in (((-0.397, -0.12), (0.397, 0.447)), ((-0.06, -0.447), (0.397, -0.12))):
        p.box(DARK, ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, 0.867), (hi[0] - lo[0], hi[1] - lo[1], 0.035))
    for a, b in (((-0.34, -0.12), (-0.06, -0.12)), ((-0.06, -0.12), (-0.06, -0.39))):                        # low walls round the hole
        props_lib.rod(p, YELLOW, (a[0], a[1], 0.95), (b[0], b[1], 0.95), w=0.02)
    facet(p, GLASS, [(-0.34, -0.121, 0.885), (-0.06, -0.121, 0.885), (-0.06, -0.121, 0.94), (-0.34, -0.121, 0.94)], (0, -1, 0))


def _flap(p):
    axis_z, y = 0.565, -0.44
    with p.part("Flap", (-0.2, y, axis_z), "hinge", "x", -60):
        p.box(DARK, (-0.2, y, 0.46), (0.272, 0.012, 0.2))
        barrel(p, CHROME, "x", (-0.2, y, axis_z), -0.337, -0.063, 0.006)
        p.box(CHROME, (-0.2, y - 0.008, 0.39), (0.1, 0.006, 0.02))
    knuckles(p, CHROME, "x", (-0.2, y, axis_z), (-0.337, -0.063), 0.006, (0, 0, 1), 0.012)


def _claw_top(p):
    for x in (-0.38, 0.38):
        for y in (-0.43, 0.43):
            p.box(CHROME, (x, y, 1.22), (0.04, 0.04, 0.74))
    for axis, y in (((0, -1, 0), -0.438), ((0, 1, 0), 0.438)):
        facet(p, GLASS, [(-0.36, y, 0.887), (0.36, y, 0.887), (0.36, y, 1.59), (-0.36, y, 1.59)], axis)
    for s in (-1, 1):
        facet(p, GLASS, [(s * 0.388, -0.41, 0.887), (s * 0.388, 0.41, 0.887), (s * 0.388, 0.41, 1.59), (s * 0.388, -0.41, 1.59)], (s, 0, 0))
    for s in (-1, 1):                                                                                       # the header: hollow, open below
        p.box(PURPLE, (s * 0.395, 0.0, 1.745), (0.03, 0.86, 0.31))
        p.box(PURPLE, (0.0, s * 0.445, 1.745), (0.82, 0.03, 0.31))
    p.box(PURPLE, (0.0, 0.0, 1.888), (0.76, 0.86, 0.024))
    block(p, AMBER, (-0.34, -0.475, 1.65), (0.34, -0.455, 1.85), r=0.03)
    for k, colour in enumerate((RED, BLUE)):
        outline = star(-0.14 + 0.28 * k, 1.75, 0.055, 0.025)
        skin(p, [ring("y", -0.482, outline), ring("y", -0.473, outline)], colour)


def claw_machine():
    """A glass box of prizes under a lit header: a four-prong claw on a gantry, a chute with a flap, a joystick panel."""
    p = prop("GH_ClawMachine_01")
    _claw_base(p)
    _flap(p)
    _prizes(p)
    _claw(p)
    _claw_top(p)
    block(p, YELLOW, (-0.03, -0.56, 0.74), (0.38, -0.44, 0.85), r=0.03, axis="x")                            # control panel
    stick(p, 0.08, -0.5, 0.85)
    for x, colour in ((0.22, RED), (0.3, BLUE)):
        disc(p, colour, (x, -0.5, 0.858), 0.025, 0.016, n=8, axis="z")
    block(p, DARK, (0.08, -0.462, 0.35), (0.3, -0.445, 0.62), r=0.012)
    coin(p, 0.19, -0.462, 0.5)
    p.slot("Prize", (-0.2, -0.33, 0.4), (0.2, 0.18, 0.14))
    p.slot("Pile", (0.0, 0.1, 1.12), (0.3, 0.3, 0.14))
    return p


# ===== Skee-ball ==================================================================================================
def _target_point(u, v, lift=0.0):
    """A point on the sloping target board: u across, v up the slope, lift out of it."""
    rise, run = 0.6, 0.62
    length = (rise * rise + run * run) ** 0.5
    return (u - 0.07, 0.75 + v * run / length - lift * rise / length, 0.98 + v * rise / length + lift * run / length)


def _hole(p, u, v, r, colour, n=10):
    loops = [[_target_point(u + radius * cos(2 * pi * k / n), v + radius * sin(2 * pi * k / n), h) for k in range(n)]
             for radius, h in ((r, 0.0), (r, 0.035), (r - 0.022, 0.035), (r - 0.022, 0.0))]
    skin(p, loops, colour, loop=True)


def _targets(p):
    board = [(-0.25, 0.0), (0.25, 0.0), (0.25, 0.84), (-0.25, 0.84)]
    skin(p, [[_target_point(u, v, h) for u, v in board] for h in (-0.03, 0.0)], BLUE)
    for r, v, colour in ((0.225, 0.29, WHITE), (0.148, 0.33, RED), (0.075, 0.37, YELLOW)):       # holes 11.5 cm for a 7.5 cm ball
        _hole(p, 0.0, v, r, colour)
        facet(p, BLACK, [_target_point(0.055 * cos(2 * pi * k / 8), 0.37 + 0.055 * sin(2 * pi * k / 8), 0.002) for k in range(8)], (0, -1, 1))
    for s in (-1, 1):
        _hole(p, s * 0.163, 0.7, 0.078, GREEN, n=8)
        facet(p, BLACK, [_target_point(s * 0.163 + 0.055 * cos(2 * pi * k / 8), 0.7 + 0.055 * sin(2 * pi * k / 8), 0.002) for k in range(8)], (0, -1, 1))


def _lane(p):
    """The bed rising gently to the hump, between two rails, over the cabinet."""
    bed = [(-1.45, 0.66), (0.3, 0.78), (0.52, 0.85), (0.68, 0.99), (0.66, 1.0), (0.5, 0.875), (0.29, 0.805), (-1.45, 0.685)]
    skin(p, [ring("x", x, bed) for x in (-0.31, 0.17)], OAK)
    body = [(-1.45, 0.45), (0.95, 0.45), (0.95, 0.9), (0.3, 0.77), (-1.45, 0.655)]
    skin(p, [ring("x", x, body) for x in (-0.345, 0.345)], RED)
    rail = [(-1.47, 0.62), (0.3, 0.74), (0.74, 0.94), (0.74, 1.08), (0.3, 0.87), (-1.47, 0.74)]
    for x0, x1 in ((-0.375, -0.31), (0.33, 0.375)):
        skin(p, [ring("x", x, rail) for x in (x0, x1)], BLUE)
    skin(p, [ring("x", x, [(-1.45, 0.69), (0.3, 0.81), (0.3, 0.775), (-1.45, 0.655)]) for x in (0.17, 0.185)], CHROME)
    gutter = [(-1.45, 0.65), (0.3, 0.77), (0.3, 0.785), (-1.45, 0.665)]
    skin(p, [ring("x", x, gutter) for x in (0.186, 0.329)], DARK)
    for k in range(6):
        y = -1.39 + 0.085 * k
        props_lib.ball(p, WALNUT, (0.258, y, 0.7025 + 0.0686 * (y + 1.45)), 0.0375, n=8, rings=3)
    for s in (-1, 1):
        for y, z in ((-1.3, 0.45), (0.8, 0.45)):
            p.box(DARK, (s * 0.29, y, z / 2), (0.09, 0.09, z), taper=1.2)


def _cage(p):
    """The sides of the target end, clear guards above them, and the head box with its score."""
    side = [(0.68, 0.9), (1.36, 0.9), (1.36, 1.7), (1.2, 1.7), (0.68, 1.12)]
    for x0, x1 in ((-0.377, -0.345), (0.345, 0.377)):
        skin(p, [ring("x", x, side) for x in (x0, x1)], RED)
    beside = [(0.66, 0.84), (0.95, 0.89), (1.36, 0.9), (1.36, 1.565), (0.75, 0.975)]        # closes the corner beside the target board
    skin(p, [ring("x", x, beside) for x in (0.171, 0.346)], RED)
    for s in (-1, 1):
        facet(p, GLASS, [(s * 0.36, 0.68, 1.122), (s * 0.36, 1.2, 1.702), (s * 0.36, 0.3, 1.45), (s * 0.36, 0.0, 0.855)], (s, 0, 0))
        props_lib.rod(p, CHROME, (s * 0.36, 0.0, 0.83), (s * 0.36, 0.3, 1.46), w=0.02)
        props_lib.rod(p, CHROME, (s * 0.36, 0.3, 1.46), (s * 0.36, 1.21, 1.71), w=0.02)
    p.box(BLACK, (0, 1.375, 1.1), (0.74, 0.03, 1.3))
    block(p, BLUE, (-0.39, 1.18, 1.7), (0.39, 1.46, 2.1), r=0.04, bev=0.012)
    p.box(BLACK, (0, 1.176, 1.86), (0.4, 0.012, 0.16))
    _digits(p, "250", lambda u, v, w, h: ((u * 1.3, 1.166, 1.86 + v * 1.3), (w * 1.3, 0.008, h * 1.3)))
    block(p, AMBER, (-0.3, 1.165, 1.97), (0.3, 1.19, 2.07), r=0.02)
    for k, colour in enumerate((RED, GREEN, RED)):
        outline = disc_outline(-0.18 + 0.18 * k, 2.02, 0.035)
        skin(p, [ring("y", 1.158, outline), ring("y", 1.168, outline)], colour)


def skee_ball():
    """A skee-ball lane: the bed rising to a hump, ringed target holes behind it, a ball gutter down one side and a lit score head."""
    p = prop("GH_SkeeBall_01")
    _lane(p)
    _targets(p)
    _cage(p)
    block(p, YELLOW, (-0.375, -1.54, 0.45), (0.375, -1.44, 0.76), r=0.02)
    for x, colour in ((-0.2, RED), (-0.1, BLUE)):
        disc(p, colour, (x, -1.545, 0.68), 0.028, 0.02, n=8)
    coin(p, 0.18, -1.54, 0.6)
    p.slot("Ball", (0.258, -0.86, 0.706), (0.08, 0.08, 0.08))
    p.slot("Player_1", (0.0, -1.9, 0.0), (0.5, 0.4, 1.7))
    return p
