"""Pinball tables (household.py registers them): one cabinet, a theme each. Under a clear glass sheet lies a playfield laid out like a real
one, sized for a 27 mm ball: a shooter lane on the right with its plunger, an arched rail that turns the ball into the field, rollover
lanes, bumpers, slingshots, in-lanes, out-lanes, two flippers and a drain into a trough. All art is our own plain shapes, painted flat.
Parts, sizes and the rolled paths are in docs/assets/briefs/appliances-fixtures.md and tests/test_arcade_paths.py."""

from math import cos, pi, sin

from appliance_games import BLUE, CYAN, AMBER, GLOW_RED, GREEN, RED, WHITE, YELLOW, coin, disc_outline, star
from appliance_kit import BLACK, CHROME, DARK, barrel, block, disc, facet, frame, oval, painted, prop, rrect, skin
import props_lib

SUNK = 0.12                     # the playfield's surface below the glass
ORANGE = "rust"
LEAF = "fabric_green"
TIMBER = "wood_dark"
HALF = 0.255                    # half the width of the playfield between the walls
FOOT, HEAD = -0.65, 0.42        # its near and far walls
EDGE = -0.60                    # the near edge of the playfield: the trough is beyond it
LANE = 0.211                    # the shooter lane's divider, its field face
MID = -0.022                    # the middle of the playfield beside the shooter lane
ARCH = (0.253, 0.198, 0.22)     # the arched rail: half-width, rise and the height of its ends
BUMPERS = ((-0.062, 0.215), (0.062, 0.215), (0.0, 0.12))     # about MID


def top(y):
    """The cabinet's top edge (where the glass lies), rising to the back."""
    return 0.93 + (y - FOOT) * 0.118


def field(x, y, lift=0.0):
    return (x, y, top(y) - SUNK + lift)


def fence(p, colour, points, thick=0.006, low=0.0, high=0.022):
    """A guide standing on the playfield through (x, y) points: square-cut lengths that overlap at the bends."""
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        run = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
        ax, ay = -(y1 - y0) / run * thick / 2, (x1 - x0) / run * thick / 2
        ends = [[field(x + ax, y + ay, low), field(x - ax, y - ay, low), field(x - ax, y - ay, high), field(x + ax, y + ay, high)]
                for x, y in ((x0, y0), (x1, y1))]
        skin(p, ends, colour)


def standing(p, colour, outline, low=0.0, high=0.022):
    """A solid shape on the sloping playfield, `low` to `high` above it."""
    skin(p, [[field(x, y, h) for x, y in outline] for h in (low, high)], colour)


def bumper(p, x, y, cap):
    disc(p, WHITE, field(x, y, 0.011), 0.018, 0.022, n=8, axis="z")
    disc(p, cap, field(x, y, 0.027), 0.032, 0.014, n=12, axis="z")               # a corner uphill: no flat to rest on


def _flipper(p, colour, sign):
    """A 75 mm flipper, its tip drooping 30 degrees to the middle: a part turning 50 degrees up on an axle at its round end. It rides
    8 mm clear of the bed, so the raised tip does not dig into the slope."""
    px, py = MID + sign * 0.09, -0.49
    tx, ty = px - sign * 0.075 * cos(pi / 6), py - 0.075 * sin(pi / 6)
    nx, ny = -sign * 0.5, cos(pi / 6)                                    # square to the flipper, up the table
    outline = [(px + nx * 0.009, py + ny * 0.009), (tx + nx * 0.005, ty + ny * 0.005), (tx - nx * 0.005, ty - ny * 0.005),
               (px - nx * 0.009, py - ny * 0.009)]
    disc(p, DARK, field(px, py, 0.00375), 0.004, 0.0075, n=8, axis="z")     # the axle
    with p.part("FlipperL" if sign < 0 else "FlipperR", field(px, py, 0.008), "hinge", "z", -sign * 50):
        standing(p, colour, outline, 0.008, 0.024)
        disc(p, colour, field(px, py, 0.017), 0.009, 0.018, n=10, axis="z")


def _trough(p):
    """Beyond the playfield's near edge the floor is lower: a drained ball drops there."""
    standing(p, BLACK, [(-HALF, FOOT), (LANE, FOOT), (LANE, EDGE), (-HALF, EDGE)], -0.052, -0.04)


def _plunger(p):
    """The shooter lane's plunger: its tip against the resting ball, the spring rod out through the front wall to a knob."""
    mid = field(0.237, -0.6137, 0.0137)
    with p.part("Plunger", mid, "slide", "y", -0.05):                                                  # pulled back and let go
        disc(p, CHROME, (mid[0], (mid[1] - 0.72) / 2, mid[2]), 0.006, mid[1] + 0.72, n=8)
        disc(p, BLACK, (mid[0], -0.732, mid[2]), 0.026, 0.032, n=8)
    frame(p, DARK, oval(mid[0], mid[2], 0.016, 0.016, n=8), oval(mid[0], mid[2], 0.0075, 0.0075, n=8), "y", -0.683, -0.675, bev=0.001)   # collar
    rest = field(0.237, -0.60, 0.0137)
    with p.part("Ball", rest, "spin", "x", 360):                                                       # the game moves it
        props_lib.ball(p, CHROME, rest, 0.0135, n=10, rings=4)


def _lane_flap(p):
    """The one-way flap across the lane's mouth: a launched ball lifts it, a ball in the field cannot go back down the lane."""
    hinge = field(0.215, 0.226, 0.016)
    disc(p, DARK, field(0.215, 0.226, 0.0035), 0.004, 0.007, n=6, axis="z")
    with p.part("Flap", hinge, "hinge", "z", 75):
        barrel(p, CHROME, "z", hinge, hinge[2] - 0.008, hinge[2] + 0.008, 0.004)
        fence(p, CHROME, ((0.217, 0.228), (0.244, 0.255)), thick=0.004, low=0.009, high=0.024)


def _playfield(p, look):
    """What every table has: bed, walls, lanes, arch, rollovers, bumpers, slingshots, flippers, targets, plunger and ball."""
    bed = [(-HALF, EDGE), (LANE, EDGE), (LANE, FOOT), (HALF, FOOT), (HALF, HEAD), (-HALF, HEAD)]
    painted(p, look["bed"], bed, look["paint"](), field, (0, 0, 1), depth=(0, 0, -0.012))
    _trough(p)
    fence(p, DARK, ((0.215, FOOT), (0.215, 0.219)), thick=0.008, high=0.03)                           # the shooter lane's divider
    rx, ry, base = ARCH
    fence(p, CHROME, [(rx * cos(pi * k / 16), base + ry * sin(pi * k / 16)) for k in range(17)], thick=0.004, high=0.03)
    _lane_flap(p)
    for offset in (-0.072, -0.024, 0.024, 0.072):                                                      # three rollover lanes
        fence(p, CHROME, ((MID + offset, 0.31), (MID + offset, 0.355)), high=0.018)
    for (x, y), cap in zip(BUMPERS, look["bumpers"]):
        bumper(p, MID + x, y, cap)
    for sign in (-1, 1):
        def at(d, y, sign=sign):
            return (MID + sign * d, y)
        standing(p, look["sling"], [at(0.148, -0.30), at(0.148, -0.40), at(0.104, -0.43)])
        fence(p, CHROME, (at(0.191, -0.30), at(0.191, -0.435), at(0.1015, -0.4815)))                   # out-lane beyond, in-lane within
        fence(p, CHROME, (at(0.236, -0.529), at(0.024, -0.60)))                                        # the apron, down to the drain
        _flipper(p, look["flipper"], sign)
    for y in (0.0, 0.04, 0.08):                                                                        # drop targets flat on the walls
        standing(p, look["target"], [(-HALF, y), (-0.243, y), (-0.243, y + 0.032), (-HALF, y + 0.032)], high=0.03)
        standing(p, look["target"], [(0.199, y - 0.06), (LANE, y - 0.06), (LANE, y - 0.028), (0.199, y - 0.028)], high=0.03)
    _plunger(p)


RAMP = ((0.13, -0.15, 0.0025), (0.13, 0.0, 0.05), (0.12, 0.12, 0.078), (0.075, 0.215, 0.078), (0.0, 0.235, 0.078), (-0.075, 0.215, 0.078),
        (-0.15, 0.15, 0.078), (-0.17, 0.05, 0.062), (-0.17, -0.12, 0.03), (-0.17, -0.27, 0.0025))          # (about MID, up, above the bed)


def _square_to(a, b):
    """The unit vector square to the step from a to b, on the table."""
    run = ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5
    return (-(b[1] - a[1]) / run, (b[0] - a[0]) / run)


CLEAR = 0.036                   # m: under a ramp lower than this a ball would wedge, so it is closed off


def _skirt(p, low, high):
    """The sides of a ramp's leg down to the bed, where the ramp is too low for a ball to pass under it; at the upper end a pointed
    closing piece turns a ball aside. `low` and `high` are two of the ramp's points, the second the higher."""
    x0, y0, h0, ax, _ = low
    x1, y1, h1, bx, _ = high
    if h0 >= CLEAR:
        return
    share = min(1.0, (CLEAR - h0) / (h1 - h0))
    x, y, h, a = x0 + (x1 - x0) * share, y0 + (y1 - y0) * share, h0 + (h1 - h0) * share, ax + (bx - ax) * share
    for s in (-1, 1):
        ends = [[field(u + s * w - 0.0015, v, 0.0), field(u + s * w + 0.0015, v, 0.0), field(u + s * w + 0.0015, v, top_h),
                 field(u + s * w - 0.0015, v, top_h)] for u, v, w, top_h in ((x0, y0, ax, max(h0 - 0.001, 0.001)), (x, y, a, h - 0.001))]
        skin(p, ends, CHROME)
    if share < 1.0:
        standing(p, CHROME, [(x - abs(a) - 0.0015, y), (x + abs(a) + 0.0015, y), (x, y + (0.026 if y1 > y0 else -0.026))], high=0.022)


def _ramp(p):
    """A wire ramp: in on the right, over the top bumpers 40 mm clear of a ball on them, down the left into the in-lane."""
    points = [(MID + x, y, h) for x, y, h in RAMP]
    for k, (x, y, h) in enumerate(points):
        ux, uy = _square_to(points[max(k - 1, 0)][:2], points[max(k, 1)][:2])
        vx, vy = _square_to((x, y), points[k + 1][:2]) if k + 1 < len(points) else (ux, uy)
        mitre = 0.012 / (1 + ux * vx + uy * vy)                                                       # keeps the gauge round a bend
        points[k] = (x, y, h, (ux + vx) * mitre, (uy + vy) * mitre)
    for (x0, y0, h0, ax, ay), (x1, y1, h1, bx, by) in zip(points, points[1:]):
        for s in (-1, 1):
            props_lib.rod(p, CHROME, field(x0 + s * ax, y0 + s * ay, h0), field(x1 + s * bx, y1 + s * by, h1), w=0.0036)
    for low, high in ((0, 1), (9, 8), (8, 7)):
        _skirt(p, points[low], points[high])
    for k in (1, 2, 6, 7):                                                                             # posts with a tie under the wires
        x, y, h, nx, ny = points[k]
        props_lib.rod(p, DARK, field(x - nx, y - ny, h - 0.0055), field(x + nx, y + ny, h - 0.0055), w=0.0036)
        props_lib.rod(p, DARK, field(x, y, 0.0), field(x, y, h - 0.0055), w=0.005)


def _inserts(spots):
    return [(colour, disc_outline(x, y, 0.012, n=8)) for x, y, colour in spots]


def _rollover_arrows(colour):
    return [(colour, [(MID + x - 0.01, 0.315), (MID + x + 0.01, 0.315), (MID + x, 0.345)]) for x in (-0.048, 0.0, 0.048)]


def _stars_paint():
    return [(RED, star(MID, -0.13, 0.12, 0.05)), (YELLOW, star(MID, -0.13, 0.07, 0.03)), (WHITE, star(MID - 0.1, 0.03, 0.03, 0.012)),
            (WHITE, star(MID + 0.11, -0.03, 0.022, 0.009)), *_rollover_arrows(YELLOW),
            *_inserts(((MID - 0.06, -0.3, AMBER), (MID, -0.33, RED), (MID + 0.06, -0.3, AMBER), (MID, -0.42, WHITE)))]


def _space_paint():
    return [(DARK, disc_outline(MID, -0.13, 0.11, n=20)), (ORANGE, disc_outline(MID, -0.13, 0.055, n=16)),
            (WHITE, [(MID - 0.018, -0.33), (MID + 0.018, -0.33), (MID, -0.25)]), (RED, [(MID - 0.04, -0.355), (MID - 0.018, -0.33), (MID - 0.018, -0.31)]),
            (RED, [(MID + 0.04, -0.355), (MID + 0.018, -0.31), (MID + 0.018, -0.33)]), (WHITE, star(MID - 0.12, 0.05, 0.022, 0.007, 4)),
            (WHITE, star(MID + 0.05, -0.02, 0.018, 0.006, 4)), *_rollover_arrows(CYAN),
            *_inserts(((MID - 0.07, -0.29, CYAN), (MID + 0.07, -0.29, CYAN), (MID, -0.42, GREEN)))]


def _haunted_paint():
    ghost = [(-0.05, -0.2), (-0.028, -0.17), (-0.01, -0.21), (0.01, -0.17), (0.028, -0.21), (0.05, -0.17), (0.035, -0.08), (0.0, -0.05),
             (-0.035, -0.08)]
    return [(BLACK, disc_outline(MID - 0.11, 0.03, 0.03, n=12)), (GREEN, disc_outline(MID - 0.11, 0.03, 0.02, n=10)),
            (WHITE, [(MID + x, y - 0.1) for x, y in ghost]), (BLACK, disc_outline(MID - 0.016, -0.19, 0.008, n=6)),
            (BLACK, disc_outline(MID + 0.016, -0.19, 0.008, n=6)), (YELLOW, disc_outline(MID + 0.11, -0.01, 0.028, n=12)), *_rollover_arrows(GREEN),
            *_inserts(((MID - 0.06, -0.36, GREEN), (MID + 0.06, -0.36, GREEN), (MID, -0.42, AMBER)))]


def _stars_art():
    side = ((RED, [(-0.55, 0.655), (-0.3, 0.685), (0.05, 0.93), (-0.2, 0.9)]), (YELLOW, [(-0.24, 0.69), (-0.1, 0.71), (0.25, 0.95), (0.11, 0.94)]),
            (WHITE, star(0.34, 0.87, 0.1, 0.042)), (YELLOW, disc_outline(-0.53, 0.83, 0.055)))
    back = (((BLUE, [(-0.3, 1.39), (0.3, 1.39), (0.3, 1.56), (0.1, 1.5), (-0.08, 1.6), (-0.3, 1.52)]), (RED, star(-0.14, 1.73, 0.13, 0.055)),
             (YELLOW, disc_outline(0.14, 1.72, 0.11, n=12))),
            ((RED, disc_outline(0.14, 1.72, 0.055)), (WHITE, star(-0.14, 1.73, 0.055, 0.024)), (WHITE, [(0.01, 1.43), (0.07, 1.62), (0.13, 1.43), (0.07, 1.47)])))
    return side, back


def _space_art():
    side = ((WHITE, star(-0.5, 0.82, 0.07, 0.022, 4)), (ORANGE, disc_outline(0.28, 0.87, 0.11, n=8)), (CYAN, [(-0.4, 0.68), (0.05, 0.86), (0.1, 0.9), (-0.38, 0.73)]),
            (RED, [(0.0, 0.84), (0.14, 0.93), (0.05, 0.94)]), (WHITE, star(-0.1, 0.77, 0.045, 0.015, 4)))
    back = (((ORANGE, disc_outline(-0.13, 1.69, 0.14, n=10)), (CYAN, [(-0.3, 1.39), (0.3, 1.39), (0.3, 1.47), (0.0, 1.52), (-0.3, 1.45)]),
             (WHITE, [(0.09, 1.52), (0.16, 1.58), (0.23, 1.52), (0.16, 1.83)]), (WHITE, star(0.23, 1.8, 0.045, 0.014, 4))),
            ((YELLOW, [(-0.3, 1.63), (-0.12, 1.69), (0.02, 1.77), (-0.14, 1.73)]), (RED, [(0.13, 1.52), (0.16, 1.43), (0.19, 1.52)])))
    return side, back


def _haunted_art():
    side = ((YELLOW, disc_outline(0.3, 0.9, 0.095, n=8)), (BLACK, [(-0.6, 0.66), (-0.4, 0.68), (-0.44, 0.8), (-0.5, 0.76), (-0.55, 0.83), (-0.6, 0.78)]),
            (GREEN, [(-0.25, 0.7), (-0.12, 0.76), (-0.02, 0.71), (0.13, 0.8), (0.15, 0.86), (0.02, 0.76), (-0.1, 0.83)]),
            (WHITE, [(-0.33, 0.79), (-0.29, 0.81), (-0.26, 0.78), (-0.23, 0.81), (-0.2, 0.78), (-0.22, 0.86), (-0.26, 0.89), (-0.3, 0.87)]))
    back = (((YELLOW, disc_outline(0.12, 1.73, 0.11, n=10)), (LEAF, [(-0.3, 1.39), (0.3, 1.39), (0.3, 1.5), (0.1, 1.55), (-0.3, 1.47)]),
             (BLACK, [(-0.26, 1.4), (-0.02, 1.4), (-0.02, 1.66), (-0.08, 1.74), (-0.08, 1.62), (-0.14, 1.62), (-0.14, 1.7), (-0.2, 1.8), (-0.26, 1.7)])),
            ((BLACK, [(0.06, 1.74), (0.1, 1.66), (0.13, 1.69), (0.16, 1.66), (0.2, 1.74), (0.15, 1.71), (0.13, 1.74), (0.11, 1.71)]),
             (ORANGE, disc_outline(0.17, 1.49, 0.07, n=8)), (AMBER, [(-0.215, 1.62), (-0.185, 1.62), (-0.185, 1.67), (-0.215, 1.67)])))
    return side, back


THEMES = {
    "stars": {"body": BLACK, "head": BLUE, "bed": BLUE, "flipper": WHITE, "sling": RED, "glow": AMBER, "button": RED, "target": YELLOW,
              "bumpers": (RED, YELLOW, RED), "art": _stars_art, "paint": _stars_paint},
    "space": {"body": "tile_blue", "head": DARK, "bed": BLACK, "flipper": WHITE, "sling": CYAN, "glow": BLUE, "button": CYAN, "target": YELLOW,
              "bumpers": (CYAN, CYAN, WHITE), "art": _space_art, "paint": _space_paint},
    "haunted": {"body": TIMBER, "head": BLACK, "bed": LEAF, "flipper": ORANGE, "sling": WHITE, "glow": "fabric_brown", "button": GREEN, "target": GREEN,
                "bumpers": (ORANGE, ORANGE, ORANGE), "art": _haunted_art, "paint": _haunted_paint},
}


def _cabinet(p, look, side_art):
    """Two sides with their art painted in, end walls and a belly: the four walls round the playfield."""
    side = [(-0.675, 0.62), (-0.675, top(-0.675)), (0.58, top(0.58)), (0.58, 0.76)]
    art = [(colour, [(y * 0.98 + 0.01, z) for y, z in outline]) for colour, outline in side_art]
    for s in (-1, 1):
        painted(p, look["body"], side, art, lambda u, v, x=s * 0.282: (x, u, v), (s, 0, 0), depth=(-0.027 * s, 0, 0))
        props_lib.rod(p, CHROME, (s * 0.269, -0.675, top(-0.675) + 0.012), (s * 0.269, HEAD, top(HEAD) + 0.012), w=0.032, h=0.026)
        disc(p, look["button"], (s * 0.289, -0.59, 0.87), 0.022, 0.016, n=8, axis="x")                  # flipper buttons
    p.box(look["body"], (0, 0.4325, top(0.4325) - 0.16), (0.52, 0.025, 0.3))
    z = top(-0.6625)
    wall = [(-0.255, z - 0.31), (0.255, z - 0.31), (0.255, z - 0.01), (-0.255, z - 0.01)]
    bore = (None, disc_outline(0.237, field(0.237, -0.6137, 0.0137)[2], 0.0075, n=8))                 # the plunger's way through
    painted(p, look["body"], wall, [bore], lambda x, h: (x, -0.675, h), (0, -1, 0), depth=(0, 0.025, 0))
    p.box(BLACK, (0, -0.06, 0.68), (0.52, 1.19, 0.04), rot=(6.7, 0, 0))


def _score(p):
    """The score window: lit figures painted on it."""
    figures = [(GLOW_RED, [(x - 0.013, 1.22), (x + 0.013, 1.22), (x + 0.013, 1.27), (x - 0.013, 1.27)]) for x in (-0.084, -0.042, 0.0, 0.042, 0.084)]
    holes = [(BLACK, [(x - 0.005, 1.228), (x + 0.005, 1.228), (x + 0.005, 1.262), (x - 0.005, 1.262)]) for x in (-0.084, -0.042, 0.0, 0.042, 0.084)]
    window = [(-0.12, 1.2), (0.12, 1.2), (0.12, 1.29), (-0.12, 1.29)]
    painted(p, BLACK, window, figures + holes, lambda x, z: (x, 0.423, z), (0, -1, 0), depth=(0, 0.02, 0))


def _backbox(p, look, layers):
    block(p, look["head"], (-0.364, 0.445, 1.1), (0.364, 0.66, 1.93), r=0.02, bev=0.012)
    p.box(BLACK, (0, 0.481, 1.05), (0.44, 0.06, 0.14))
    frame(p, CHROME, rrect(-0.335, 0.335, 1.36, 1.9, 0.025, seg=1), rrect(-0.305, 0.305, 1.39, 1.87, 0.015, seg=1), "y", 0.427, 0.45, bev=0.004)
    glass = [(-0.307, 1.388), (0.307, 1.388), (0.307, 1.872), (-0.307, 1.872)]
    painted(p, look["glow"], glass, [mark for layer in layers for mark in layer], lambda x, z: (x, 0.435, z), (0, -1, 0), depth=(0, 0.012, 0))
    block(p, DARK, (-0.33, 0.43, 1.15), (0.33, 0.45, 1.34), r=0.02)
    for x in (-0.23, 0.23):
        disc(p, BLACK, (x, 0.427, 1.245), 0.068, 0.012, n=8)
        disc(p, CHROME, (x, 0.419, 1.245), 0.022, 0.006, n=6)
    _score(p)


def _front(p, look):
    """Lockdown bar, coin door, start button and the four splayed legs."""
    p.box(CHROME, (0, -0.675, top(-0.675) - 0.005), (0.57, 0.055, 0.045))
    block(p, DARK, (-0.15, -0.695, 0.66), (0.15, -0.674, 0.85), r=0.012)
    for x in (-0.07, 0.07):
        p.box(GLOW_RED, (x, -0.697, 0.805), (0.03, 0.006, 0.045))
    coin(p, 0.0, -0.695, 0.73)
    disc(p, look["button"], (-0.19, -0.683, 0.85), 0.024, 0.02, n=8)
    for x, y, z in ((-0.258, -0.615, 0.7), (0.258, -0.615, 0.7), (-0.258, 0.53, 0.81), (0.258, 0.53, 0.81)):
        foot = (x * 1.11, y - 0.03 if y < 0 else y + 0.05, 0.025)
        props_lib.rod(p, CHROME, foot, (x * 1.05, y, z), w=0.048)
        disc(p, DARK, (foot[0], foot[1], 0.015), 0.02, 0.03, n=8, axis="z")


def _table(name, theme):
    look = THEMES[theme]
    p = prop(name)
    side_art, back_art = look["art"]()
    _cabinet(p, look, side_art)
    _playfield(p, look)
    if theme == "space":
        _ramp(p)
    facet(p, "clear_glass", [(-0.256, FOOT, top(FOOT)), (0.256, FOOT, top(FOOT)), (0.256, HEAD, top(HEAD)), (-0.256, HEAD, top(HEAD))], (0, 0, 1))
    _backbox(p, look, back_art)
    _front(p, look)
    return p


def pinball():
    return _table("GH_Pinball_01", "stars")


def pinball_space():
    return _table("GH_Pinball_02", "space")


def pinball_haunted():
    return _table("GH_Pinball_03", "haunted")
