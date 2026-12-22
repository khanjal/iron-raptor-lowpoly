"""Pinball tables (household.py registers them): one cabinet, a theme each. Every table has a sunken playfield of real shapes under a clear
glass sheet, so one looks down into it. All art is plain shapes of our own. Parts and sizes are in docs/assets/briefs/appliances-fixtures.md."""

from appliance_games import BLUE, CYAN, AMBER, GLOW_RED, GREEN, RED, WHITE, YELLOW, coin, disc_outline, star
from appliance_kit import BLACK, CHROME, DARK, block, disc, facet, frame, prop, ring, rrect, skin
import props_lib

SUNK = 0.11                     # the playfield's surface below the glass
ORANGE = "rust"
LEAF = "fabric_green"
MID = -0.047                    # the middle of the playfield beside the shooter lane
BALL = 0.019                    # the ball's radius
TIMBER = "wood_dark"
STONE = "concrete"


def top(y):
    """The cabinet's top edge (where the glass lies), rising to the back."""
    return 0.93 + (y + 0.69) * 0.118


def field(x, y, lift=0.0):
    return (x, y, top(y) - SUNK + lift)


def plate(p, colour, outline, low, high):
    """A flat shape lying on the sloping playfield, `low` to `high` above it."""
    skin(p, [[field(x, y, h) for x, y in outline] for h in (low, high)], colour)


def rail(p, colour, points, width=0.012, height=0.02):
    """A guide along the playfield through (x, y, lift) points."""
    for a, b in zip(points, points[1:]):
        props_lib.rod(p, colour, field(*a), field(*b), w=width, h=height)


def mushroom(p, x, y, cap, radius=0.058):
    disc(p, WHITE, field(x, y, 0.024), radius * 0.48, 0.048, n=6, axis="z")
    disc(p, cap, field(x, y, 0.058), radius, 0.022, n=8, axis="z")
    disc(p, WHITE, field(x, y, 0.072), radius * 0.4, 0.008, n=6, axis="z")


def _lower_field(p, look):
    """What every table has at the player's end: drain, flippers, slingshots, in-lanes and out-lanes, apron guides, shooter lane, ball.
    The playfield left of the shooter lane is what the flippers are centred on, so a ball has a way past every part of it."""
    plate(p, BLACK, [(MID - 0.055, -0.655), (MID + 0.055, -0.655), (MID + 0.075, -0.56), (MID - 0.075, -0.56)], -0.002, 0.003)     # the drain
    for s, edge in ((-1, -0.308), (1, 0.214)):
        def x(d, s=s):
            return MID + s * d
        rail(p, look["flipper"], ((x(0.13), -0.47, 0.03), (x(0.042), -0.535, 0.026)), width=0.036, height=0.024)
        disc(p, look["sling"], field(x(0.13), -0.47, 0.03), 0.02, 0.045, n=6, axis="z")
        plate(p, look["sling"], [(x(0.15), -0.375), (x(0.09), -0.36), (x(0.155), -0.23)], 0.0, 0.035)
        rail(p, CHROME, ((x(0.212), -0.2, 0.02), (x(0.21), -0.39, 0.02), (x(0.13), -0.47, 0.02)))
        rail(p, CHROME, ((edge, -0.56, 0.012), (x(0.07), -0.65, 0.012)))                       # the apron: rolls an out-lane ball to the drain
    rail(p, DARK, ((0.218, -0.66, 0.016), (0.218, 0.2, 0.016)), height=0.032)                                  # shooter lane
    props_lib.ball(p, CHROME, field(0.256, -0.5, 0.019), BALL, n=6, rings=3)
    disc(p, DARK, field(0.256, -0.62, 0.016), 0.014, 0.03, n=6, axis="z")


def _targets(p, spots, colour):
    """A bank of standing drop targets."""
    for x, y in spots:
        props_lib.rod(p, colour, field(x, y, 0.0), field(x, y, 0.046), w=0.036, h=0.012)


def _lamps(p, spots):
    for x, y, colour in spots:
        disc(p, colour, field(x, y, 0.002), 0.024, 0.006, n=6, axis="z")


def _stars_field(p):
    for x, y, colour in ((-0.12, 0.08, RED), (0.11, 0.06, YELLOW), (-0.005, 0.22, RED)):
        mushroom(p, x, y, colour)
    plate(p, YELLOW, star(0.0, -0.09, 0.1, 0.042), -0.002, 0.004)
    rail(p, GLOW_RED, ((-0.245, -0.17, 0.008), (-0.25, 0.02, 0.035), (-0.235, 0.2, 0.06), (-0.17, 0.3, 0.06), (-0.07, 0.33, 0.04)), 0.05, 0.01)
    for x in (-0.14, -0.045, 0.05):
        rail(p, CHROME, ((x, 0.29, 0.015), (x, 0.355, 0.015)), height=0.03)
    _targets(p, ((0.19, -0.1), (0.19, -0.04), (0.19, 0.02)), WHITE)
    _lamps(p, ((-0.09, 0.32, GREEN), (0.0, 0.32, AMBER), (0.0, -0.24, WHITE), (-0.055, -0.31, AMBER), (0.055, -0.31, GREEN)))


def _space_field(p):
    plate(p, DARK, disc_outline(0.0, 0.12, 0.19, n=10), -0.002, 0.003)                        # an orbit
    plate(p, ORANGE, disc_outline(0.0, 0.12, 0.07, n=8), 0.0, 0.006)
    for x, y, colour in ((-0.13, 0.2, CYAN), (0.13, 0.2, CYAN), (0.0, 0.01, WHITE)):
        mushroom(p, x, y, colour, radius=0.052)
    loop = [(0.19 * x, 0.12 + 0.19 * y, 0.05) for x, y in ((-1.0, 0.0), (-0.75, 0.66), (0.0, 1.0), (0.75, 0.66), (1.0, 0.0))]
    rail(p, CHROME, loop, width=0.01, height=0.012)                                           # a wire ramp round the top
    rail(p, CHROME, [(x * 0.82, 0.12 + (y - 0.12) * 0.82, z) for x, y, z in loop], width=0.01, height=0.012)
    rail(p, CHROME, ((-0.19, 0.12, 0.05), (-0.23, -0.18, 0.012)), width=0.035, height=0.008)
    plate(p, WHITE, [(-0.03, -0.3), (0.03, -0.3), (0.0, -0.13)], 0.0, 0.004)                  # a rocket
    plate(p, RED, [(-0.07, -0.33), (-0.03, -0.3), (-0.03, -0.27)], 0.0, 0.004)
    plate(p, RED, [(0.07, -0.33), (0.03, -0.27), (0.03, -0.3)], 0.0, 0.004)
    _targets(p, ((-0.2, -0.05), (-0.2, 0.0), (0.18, -0.08), (0.18, -0.02)), YELLOW)
    _lamps(p, ((-0.1, -0.2, CYAN), (0.1, -0.2, CYAN), (0.0, 0.34, GREEN)))


def _haunted_field(p):
    for x, y, radius in ((-0.14, 0.02, 0.055), (0.05, 0.13, 0.065), (0.14, -0.06, 0.048)):    # pumpkin bumpers
        mushroom(p, x, y, ORANGE, radius)
    plate(p, BLACK, disc_outline(-0.12, 0.27, 0.06, n=8), -0.002, 0.004)                     # a crypt hole
    plate(p, GREEN, disc_outline(-0.12, 0.27, 0.075, n=8), -0.003, 0.001)
    for x, y in ((0.02, 0.31), (0.12, 0.3)):                                   # gravestones
        props_lib.rod(p, STONE, field(x, y, 0.0), field(x, y, 0.06), w=0.045, h=0.016)
        disc(p, STONE, field(x, y, 0.06), 0.0225, 0.016, n=6, axis="y")
    rail(p, LEAF, ((-0.24, -0.18, 0.008), (-0.24, -0.02, 0.04), (-0.15, 0.1, 0.06), (-0.22, 0.2, 0.05), (-0.2, 0.33, 0.02)), 0.045, 0.01)
    plate(p, WHITE, [(-0.05, -0.29), (-0.02, -0.26), (0.0, -0.3), (0.02, -0.26), (0.05, -0.29), (0.035, -0.19), (0.0, -0.16), (-0.035, -0.19)],
          0.0, 0.004)                                                                         # a ghost
    for x in (-0.018, 0.018):
        plate(p, BLACK, disc_outline(x, -0.2, 0.009, n=4), 0.004, 0.006)
    _targets(p, ((0.2, 0.08), (-0.19, 0.12)), GREEN)
    _lamps(p, ((-0.09, -0.1, GREEN), (0.09, -0.14, GREEN)))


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
    "stars": {"body": BLACK, "head": BLUE, "bed": BLUE, "flipper": YELLOW, "sling": RED, "glow": AMBER, "button": RED, "art": _stars_art, "field": _stars_field},
    "space": {"body": "tile_blue", "head": DARK, "bed": BLACK, "flipper": WHITE, "sling": CYAN, "glow": BLUE, "button": CYAN, "art": _space_art,
              "field": _space_field},
    "haunted": {"body": TIMBER, "head": BLACK, "bed": LEAF, "flipper": ORANGE, "sling": WHITE, "glow": "fabric_brown", "button": GREEN, "art": _haunted_art,
                "field": _haunted_field},
}


def _cabinet(p, look, side_art):
    """Hollow: two sides with their art, end walls and a belly, open under the glass."""
    side = [(-0.69, 0.62), (-0.69, top(-0.69)), (0.55, top(0.55)), (0.55, 0.74)]
    for s in (-1, 1):
        skin(p, [ring("x", s * 0.315, side), ring("x", s * 0.34, side)], look["body"])
        for k, (colour, outline) in enumerate(side_art):                        # each a hair further out: overlaps never share a plane
            skin(p, [ring("x", s * 0.3395, outline), ring("x", s * (0.3425 + 0.0005 * k), outline)], colour)
        props_lib.rod(p, CHROME, (s * 0.328, -0.69, top(-0.69) + 0.012), (s * 0.328, 0.37, top(0.37) + 0.012), w=0.04, h=0.026)
        disc(p, look["button"], (s * 0.347, -0.6, 0.86), 0.022, 0.016, n=6, axis="x")                   # flipper buttons
    for y in (-0.672, 0.532):
        p.box(look["body"], (0, y, top(y) - 0.16), (0.64, 0.035, 0.27))
    p.box(BLACK, (0, -0.06, 0.68), (0.64, 1.19, 0.04), rot=(6.7, 0, 0))


def _backbox(p, look, layers):
    block(p, look["head"], (-0.364, 0.37, 1.1), (0.364, 0.6, 1.93), r=0.02, bev=0.012)
    p.box(BLACK, (0, 0.406, 1.05), (0.5, 0.06, 0.14))
    frame(p, CHROME, rrect(-0.335, 0.335, 1.36, 1.9, 0.025, seg=1), rrect(-0.305, 0.305, 1.39, 1.87, 0.015, seg=1), "y", 0.352, 0.375, bev=0.004)
    p.box(look["glow"], (0, 0.366, 1.63), (0.614, 0.012, 0.484))
    pieces = [(k, colour, outline) for k, layer in enumerate(layers) for colour, outline in layer]
    for n, (k, colour, outline) in enumerate(pieces):
        front = 0.355 - 0.004 * k - 0.0005 * n
        skin(p, [ring("y", front, outline), ring("y", 0.362 - 0.004 * k, outline)], colour)
    block(p, DARK, (-0.33, 0.355, 1.15), (0.33, 0.375, 1.34), r=0.02)
    for x in (-0.23, 0.23):
        disc(p, BLACK, (x, 0.352, 1.245), 0.068, 0.012, n=8)
        disc(p, CHROME, (x, 0.344, 1.245), 0.022, 0.006, n=6)
    p.box(BLACK, (0, 0.352, 1.245), (0.24, 0.008, 0.09))                                      # score window
    for k in range(5):
        p.box(GLOW_RED, (-0.084 + 0.042 * k, 0.346, 1.245), (0.026, 0.006, 0.05))


def _front(p, look):
    """Lockdown bar, coin door, plunger, start button and the four splayed legs."""
    p.box(CHROME, (0, -0.69, top(-0.69) - 0.005), (0.68, 0.055, 0.045))
    block(p, DARK, (-0.15, -0.71, 0.66), (0.15, -0.69, 0.85), r=0.012)
    for x in (-0.07, 0.07):
        p.box(GLOW_RED, (x, -0.712, 0.805), (0.03, 0.006, 0.045))
    coin(p, 0.0, -0.71, 0.73)
    disc(p, CHROME, (0.25, -0.735, 0.85), 0.008, 0.09, n=6)                                   # spring plunger
    for y in (-0.715, -0.75):
        disc(p, DARK, (0.25, y, 0.85), 0.016, 0.008, n=6)
    disc(p, BLACK, (0.25, -0.784, 0.85), 0.027, 0.03, n=6)
    disc(p, look["button"], (-0.23, -0.699, 0.85), 0.026, 0.02, n=6)
    for x, y, z in ((-0.315, -0.63, 0.7), (0.315, -0.63, 0.7), (-0.315, 0.49, 0.8), (0.315, 0.49, 0.8)):
        foot = (x * 1.09, y - 0.03 if y < 0 else y + 0.05, 0.025)
        props_lib.rod(p, CHROME, foot, (x * 1.04, y, z), w=0.048)
        disc(p, DARK, (foot[0], foot[1], 0.015), 0.02, 0.03, n=6, axis="z")


def _table(name, theme):
    look = THEMES[theme]
    p = prop(name)
    side_art, back_art = look["art"]()
    _cabinet(p, look, side_art)
    bed = [(-0.67, top(-0.67) - SUNK - 0.03), (-0.67, top(-0.67) - SUNK), (0.37, top(0.37) - SUNK), (0.37, top(0.37) - SUNK - 0.03)]
    skin(p, [ring("x", x, bed) for x in (-0.312, 0.312)], look["bed"])
    _lower_field(p, look)
    look["field"](p)
    facet(p, "clear_glass", [(-0.314, -0.66, top(-0.66)), (0.314, -0.66, top(-0.66)), (0.314, 0.37, top(0.37)), (-0.314, 0.37, top(0.37))],
          (0, 0, 1))
    _backbox(p, look, back_art)
    _front(p, look)
    return p


def pinball():
    return _table("GH_Pinball_01", "stars")


def pinball_space():
    return _table("GH_Pinball_02", "space")


def pinball_haunted():
    return _table("GH_Pinball_03", "haunted")
