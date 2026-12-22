"""Bathroom fixtures and the heating and utility pieces of the house (household.py and interactive.py register them). Parts and sizes are
in docs/assets/briefs/appliances-fixtures.md."""

from appliance_kit import (BLACK, CHROME, DARK, DOOR, PORCELAIN, WHITE, add_option, barrel, block, disc, frame, inset, knuckles, legs, oval,
                           painted, pane, prop, ring, rrect, shell, skin, side_door,
                           slab)

TILE = "tile_blue"
COPPER = "copper"
WOOD = "wood_dark"
BRICK = "brick"
CREAM = "enamel_cream"
FLAME = "glow_amber"
STYLE = "Style"


# ===== Bathroom ===================================================================================================
def toilet():
    """Close-coupled: oval seat over a real bowl, a lid that lifts against the tank, tank with a flush button."""
    p = prop("GH_Toilet_01")
    n = 14
    foot = [(0.0, 0.11, 0.17, -0.04), (0.045, 0.095, 0.145, -0.035), (0.17, 0.09, 0.13, -0.045), (0.29, 0.165, 0.185, -0.08),
            (0.385, 0.188, 0.195, -0.08)]
    rings = [ring("z", z, oval(0, cy, rx, ry, n=n, p=2.3)) for z, rx, ry, cy in foot]
    rings += [ring("z", z, oval(0, cy, rx, ry, n=n)) for z, rx, ry, cy in ((0.385, 0.145, 0.15, -0.085), (0.31, 0.11, 0.115, -0.08),
                                                                           (0.26, 0.055, 0.06, -0.07))]
    skin(p, rings, [PORCELAIN] * 8 + ["water_blue"])
    frame(p, PORCELAIN, oval(0, -0.08, 0.205, 0.2, n=n), oval(0, -0.09, 0.128, 0.135, n=n), "z", 0.412, 0.38, bev=0.008)
    block(p, PORCELAIN, (-0.17, 0.06, 0.26), (0.17, 0.2, 0.383), r=0.03, bev=0.015, axis="z")           # the neck behind the bowl
    knuckles(p, CHROME, "x", (0, 0.07, 0.425), (-0.05, 0.05), 0.011, (0, 0, -1), 0.035)            # seat hinges
    block(p, PORCELAIN, (-0.2, 0.11, 0.36), (0.2, 0.275, 0.615), r=0.03, bev=0.012, axis="z")           # tank
    block(p, PORCELAIN, (-0.21, 0.098, 0.605), (0.21, 0.28, 0.645), r=0.03, bev=0.01, axis="z")         # its lid
    disc(p, CHROME, (0, 0.188, 0.648), 0.032, 0.016, n=10, axis="z")
    with p.part("Lid", pivot=(0, 0.07, 0.425), axis="x", limit=-90):
        barrel(p, PORCELAIN, "x", (0, 0.07, 0.425), -0.05, 0.05, 0.011)
        slab(p, PORCELAIN, [(x, min(y, 0.048)) for x, y in oval(0, -0.105, 0.2, 0.175, n=n)], "z", 0.414, 0.436, bev=0.008)
        p.box(PORCELAIN, (0, 0.058, 0.425), (0.1, 0.024, 0.022))                                        # the tongue to the hinge
    return p


def _claw_foot(p, sx, sy):
    path = ((0.0, 0.60, 0.245, 0.045), (0.035, 0.595, 0.235, 0.022), (0.09, 0.57, 0.215, 0.028), (0.17, 0.555, 0.2, 0.05))
    skin(p, [ring("z", z, oval(sx * x, sy * y, r, r, n=6)) for z, x, y, r in path], CHROME)


def _bath_taps(p, x, deck):
    """A tap column with a spout over the bath and two cross handles, standing on the rim at x."""
    disc(p, CHROME, (x, 0, deck + 0.05), 0.024, 0.11, axis="z")
    disc(p, CHROME, (x - 0.065, 0, deck + 0.1), 0.018, 0.15, axis="x")
    disc(p, CHROME, (x - 0.135, 0, deck + 0.085), 0.018, 0.04, axis="z")
    disc(p, CHROME, (x, 0, deck + 0.122), 0.03, 0.036, axis="z")
    for y in (-0.095, 0.095):
        disc(p, CHROME, (x, y, deck + 0.035), 0.016, 0.075, axis="z")
        p.box(CHROME, (x, y, deck + 0.076), (0.07, 0.018, 0.018))
        p.box(CHROME, (x, y, deck + 0.0765), (0.018, 0.07, 0.015))


def _claw_bath(p):
    shell_rings = ((0.11, 0.62, 0.22), (0.19, 0.73, 0.305), (0.38, 0.80, 0.345), (0.555, 0.81, 0.35), (0.575, 0.85, 0.375),
                   (0.62, 0.845, 0.372), (0.62, 0.77, 0.305), (0.3, 0.67, 0.25), (0.22, 0.56, 0.19))
    skin(p, [ring("z", z, oval(0, 0, rx, ry, n=20, p=3.0)) for z, rx, ry in shell_rings], PORCELAIN)
    for sx in (-1, 1):
        for sy in (-1, 1):
            _claw_foot(p, sx, sy)
    _bath_taps(p, 0.805, 0.61)


def _built_in_bath(p):
    """Against the walls: a flat deck round a hollow basin, a front apron with three tiled panels."""
    body = rrect(-0.84, 0.84, -0.36, 0.368, 0.015)
    deck = rrect(-0.85, 0.85, -0.375, 0.375, 0.02)
    basin = rrect(-0.73, 0.69, -0.27, 0.28, 0.14)
    floor = rrect(-0.63, 0.57, -0.2, 0.21, 0.1)
    skin(p, [ring("z", 0.0, body), ring("z", 0.55, body), ring("z", 0.56, deck), ring("z", 0.6, deck), ring("z", 0.6, basin),
             ring("z", 0.22, floor)], PORCELAIN)
    for k in (-1, 0, 1):
        frame(p, TILE, rrect(k * 0.54 - 0.24, k * 0.54 + 0.24, 0.07, 0.49, 0.02, seg=1),
              rrect(k * 0.54 - 0.205, k * 0.54 + 0.205, 0.105, 0.455, 0.015, seg=1), "y", -0.372, -0.356, bev=0.004)
        p.box(TILE, (k * 0.54, -0.361, 0.28), (0.418, 0.008, 0.358))
    _bath_taps(p, 0.77, 0.6)


def tub():
    """Two styles of the same 1.7 x 0.75 m bath: built in (the default, as before) and a roll-top on claw feet."""
    p = prop("GH_Tub_01")
    disc(p, CHROME, (0, 0, 0.222), 0.035, 0.012, axis="z")                                     # the plug, shared by both styles
    add_option(p, STYLE, "Built-in", True, 0, _built_in_bath)
    add_option(p, STYLE, "Claw-foot", False, 1, _claw_bath)
    p.emit("sound", "Water", pos=(0, 0, 0.375), event="tap_water", loop=True, loudness=0.25, when="on")
    p.emit("switch", "Tap", pos=(0.68, 0, 0.6), controls=["Water"], action="toggle", by=["human", "alien"])
    p.trait("noisy")
    p.slot("Plug", (0, 0, 0.23), (0.07, 0.07, 0.02))
    return p


def sink_bath():
    p = prop("GH_Sink_Bath_01")
    column = ((0.0, 0.13, 0.11), (0.04, 0.115, 0.095), (0.14, 0.07, 0.065), (0.55, 0.062, 0.058), (0.72, 0.09, 0.08), (0.8, 0.13, 0.11))
    skin(p, [ring("z", z, oval(0, 0.05, rx, ry, n=10)) for z, rx, ry in column], PORCELAIN)
    bowl = ((0.74, 0.15, 0.11, -0.01, 3), (0.8, 0.235, 0.165, -0.02, 3), (0.87, 0.268, 0.19, -0.02, 4), (0.875, 0.275, 0.198, -0.02, 4),
            (0.915, 0.275, 0.198, -0.02, 4), (0.915, 0.225, 0.13, -0.06, 3), (0.85, 0.18, 0.1, -0.055, 2.5), (0.81, 0.06, 0.04, -0.05, 2))
    skin(p, [ring("z", z, oval(0, cy, rx, ry, n=20, p=q)) for z, rx, ry, cy, q in bowl], PORCELAIN)
    disc(p, CHROME, (0, -0.05, 0.812), 0.025, 0.008, axis="z")
    block(p, PORCELAIN, (-0.265, 0.12, 0.905), (0.265, 0.21, 0.945), r=0.025, bev=0.012, axis="z")      # tap deck
    p.cyl(CHROME, (0, 0.165, 0.985), 0.022, 0.09, n=8, top_radius=0.018)
    block(p, CHROME, (-0.018, 0.04, 1.015), (0.018, 0.18, 1.045), r=0.01, bev=0.004)
    disc(p, CHROME, (0, 0.055, 1.005), 0.013, 0.03, axis="z")
    for x in (-0.15, 0.15):
        disc(p, CHROME, (x, 0.165, 0.97), 0.02, 0.055, axis="z")
        p.box(CHROME, (x, 0.165, 1.0), (0.08, 0.02, 0.018))
        p.box(CHROME, (x, 0.165, 1.0005), (0.02, 0.08, 0.015))
    p.slot("Plug", (0, -0.05, 0.817), (0.05, 0.05, 0.02))
    return p


def _shower_door(p):
    """The glass door in the front screen, hinged on the right-hand post."""
    pivot = (0.4035, -0.43, 0)
    knuckles(p, CHROME, "z", pivot, (0.16, 1.89), 0.008, (1, 0, 0), 0.01)
    with side_door(p, DOOR, "right", 0.4035, -0.43, 1.02, limit=92):
        barrel(p, CHROME, "z", pivot, 0.16, 1.89, 0.008)
        frame(p, CHROME, rrect(-0.401, 0.3945, 0.128, 1.922, 0.008, seg=1), rrect(-0.381, 0.375, 0.148, 1.902, 0.006, seg=1), "y", -0.438, -0.422,
              bev=0.002)
        pane(p, "y", -0.43, rrect(-0.385, 0.379, 0.144, 1.906, 0.006, seg=1))
        block(p, CHROME, (-0.37, -0.466, 0.95), (-0.35, -0.448, 1.25), r=0.006)                       # pull
        for z in (0.98, 1.22):
            p.box(CHROME, (-0.362, -0.444, z), (0.016, 0.018, 0.016))


def shower():
    """A corner cubicle: tiled back and left walls, clear screens in chrome frames on the other two sides, a rose on an arm."""
    p = prop("GH_Shower_01")
    frame(p, PORCELAIN, rrect(-0.455, 0.455, -0.455, 0.455, 0.02, seg=1), rrect(-0.41, 0.41, -0.41, 0.41, 0.05, seg=1), "z", 0.1, 0.03)
    block(p, PORCELAIN, (-0.42, -0.42, 0.0), (0.42, 0.42, 0.05), r=0.02, axis="z")
    wall = [(-0.455, 0.1), (0.455, 0.1), (0.455, 2.0), (-0.455, 2.0)]
    courses = [(PORCELAIN, [(-0.405, z - 0.006), (0.405, z - 0.006), (0.405, z + 0.006), (-0.405, z + 0.006)]) for z in (0.55, 1.03, 1.51)]
    painted(p, TILE, wall, courses, lambda x, z: (x, 0.405, z), (0, -1, 0), depth=(0, 0.06, 0))              # back wall, the grout in it
    side = [(-0.455, 0.1), (0.41, 0.1), (0.41, 2.0), (-0.455, 2.0)]
    courses = [(PORCELAIN, [(-0.44, z - 0.006), (0.4, z - 0.006), (0.4, z + 0.006), (-0.44, z + 0.006)]) for z in (0.55, 1.03, 1.51)]
    painted(p, TILE, side, courses, lambda y, z: (-0.405, y, z), (1, 0, 0), depth=(-0.06, 0, 0))             # left wall
    for x, y in ((0.43, -0.43), (-0.43, -0.43), (0.43, 0.41)):
        p.box(CHROME, (x, y, 1.02), (0.035, 0.035, 1.88))                                               # posts
    for z in (0.11, 1.94):
        p.box(CHROME, (0, -0.43, z), (0.84, 0.028, 0.03))
        p.box(CHROME, (0.43, -0.01, z), (0.028, 0.82, 0.03))
    pane(p, "x", 0.43, rrect(-0.425, 0.405, 0.115, 1.935, 0.01, seg=1), outward=1)
    _shower_door(p)
    disc(p, CHROME, (-0.2, 0.3, 1.9), 0.012, 0.22, n=6, axis="y")                                       # arm
    skin(p, [ring("z", z, oval(-0.2, 0.19, r, r, n=10)) for z, r in ((1.845, 0.085), (1.87, 0.085), (1.9, 0.02))], CHROME)
    disc(p, CHROME, (-0.2, 0.401, 1.9), 0.035, 0.008, axis="y")                                       # the arm's wall plate
    for x in (-0.26, -0.14):
        disc(p, COPPER, (x, 0.476, 1.1), 0.014, 0.024, n=6, axis="y")                                 # supply stubs on the back
    disc(p, CHROME, (-0.2, 0.39, 1.1), 0.05, 0.035, axis="y")                                           # valve
    p.box(CHROME, (-0.2, 0.365, 1.1), (0.018, 0.02, 0.085))
    disc(p, CHROME, (0, 0, 0.052), 0.04, 0.008, axis="z")                                               # drain
    p.emit("sound", "Water", pos=(-0.2, 0.19, 1.8), event="shower", loop=True, loudness=0.3, when="on")
    p.emit("switch", "Tap", pos=(-0.2, 0.35, 1.1), controls=["Water"], action="toggle", by=["human", "alien"])
    p.trait("noisy")
    return p


def mirror():
    p = prop("GH_Mirror_01")
    frame(p, WOOD, rrect(-0.25, 0.25, -0.35, 0.35, 0.05), rrect(-0.205, 0.205, -0.305, 0.305, 0.03), "y", -0.018, 0.018, bev=0.012)
    block(p, WOOD, (-0.215, 0.004, -0.315), (0.215, 0.016, 0.315), r=0.03)
    slab(p, "glass", rrect(-0.212, 0.212, -0.312, 0.312, 0.035), "y", -0.006, 0.006, bev=0.002)
    return p


def towel_rail():
    p = prop("GH_TowelRail_01")
    disc(p, CHROME, (0, -0.035, 0.0), 0.014, 0.68, axis="x")
    for x in (-0.335, 0.335):
        block(p, CHROME, (x - 0.015, -0.055, -0.02), (x + 0.015, 0.05, 0.02), r=0.008)
        disc(p, CHROME, (x, 0.054, 0.0), 0.015, 0.012, axis="y")
    profile = [(-0.06, -0.358), (-0.06, 0.012), (-0.048, 0.024), (-0.022, 0.024), (-0.012, 0.012), (-0.012, -0.22), (-0.024, -0.22),
               (-0.024, 0.006), (-0.046, 0.006), (-0.046, -0.358)]
    skin(p, [ring("x", x, profile) for x in (-0.25, 0.25)], "fabric_blue")
    p.box("cream", (0, -0.0615, -0.3), (0.5, 0.004, 0.035))                                             # the towel's stripe
    return p


# ===== Heat and utilities =========================================================================================
def fireplace():
    p = prop("GH_Fireplace_01")
    shell(p, BRICK, BLACK, rrect(-0.9, 0.9, 0.0, 2.0, 0.02, seg=1), rrect(-0.45, 0.45, 0.08, 0.86, 0.01, 0.22, seg=1), -0.15, 0.35, 0.22)
    for k in range(7):                                                                                  # the arch's soldier bricks
        p.box(BRICK, (-0.426 + 0.142 * k, -0.159, 0.942), (0.128, 0.022, 0.135))
    for x, z in ((-0.72, 0.35), (-0.64, 0.82), (0.68, 0.55), (0.74, 1.5), (-0.6, 1.62), (0.2, 1.76)):
        p.box(BRICK, (x, -0.157, z + 0.04), (0.22, 0.018, 0.08))                                       # a few proud bricks
    block(p, WOOD, (-1.0, -0.35, 1.08), (1.0, -0.13, 1.2), r=0.02, bev=0.012, axis="x")                 # mantel
    for x in (-0.78, 0.78):
        skin(p, [ring("x", x + dx, [(-0.149, 0.9), (-0.149, 1.085), (-0.29, 1.085)]) for dx in (-0.06, 0.06)], WOOD)
    block(p, BRICK, (-0.42, -0.05, 1.99), (0.42, 0.41, 3.14), r=0.015)                                  # chimney breast
    block(p, "concrete", (-0.45, -0.09, 3.12), (0.45, 0.45, 3.2), r=0.015, axis="z")
    block(p, "concrete", (-0.8, -0.7, 0.0), (0.8, -0.14, 0.08), r=0.03, bev=0.012, axis="z")            # hearth
    for x in (-0.3, -0.1, 0.1, 0.3):
        p.box(BLACK, (x, 0.02, 0.095), (0.025, 0.3, 0.03))                                              # grate
    for k, x in enumerate((-0.18, -0.06, 0.07, 0.19)):
        p.cyl(FLAME, (x, 0.19, 0.17 + 0.03 * (k % 2)), 0.06, 0.17 + 0.06 * (k % 2), n=6, top_radius=0.006)
    p.slot("Firebox", (0, 0.0, 0.11), (0.6, 0.24, 0.4))
    return p


def _stove_door(p):
    knuckles(p, DARK, "z", (-0.1775, -0.1945, 0), (0.258, 0.582), 0.0125, (0, 1, 0), 0.0145)
    with p.part(DOOR, pivot=(-0.1775, -0.1945, 0.42), axis="z", limit=-105):
        barrel(p, DARK, "z", (-0.1775, -0.1945, 0), 0.258, 0.582, 0.0125)
        window = rrect(-0.12, 0.12, 0.31, 0.52, 0.07, seg=2)
        frame(p, DARK, rrect(-0.1775, 0.19, 0.258, 0.582, 0.012, seg=2), window, "y", -0.207, -0.182, bev=0.008)
        pane(p, "y", -0.194, inset(window, -0.006))
        for x in (-0.04, 0.04):
            p.box(BLACK, (x, -0.204, 0.415), (0.01, 0.008, 0.23))
        disc(p, CHROME, (0.155, -0.217, 0.42), 0.014, 0.03, axis="y")
        p.box(CHROME, (0.155, -0.233, 0.385), (0.022, 0.012, 0.09))


def wood_stove():
    p = prop("GH_WoodStove_01")
    body = rrect(-0.235, 0.235, 0.17, 0.66, 0.02, seg=2)
    shell(p, BLACK, DARK, body, rrect(-0.165, 0.165, 0.27, 0.57, 0.02, seg=2), -0.18, 0.19, 0.15)
    p.box(DARK, (0, -0.005, 0.276), (0.29, 0.28, 0.012))                                              # grate
    for k, x in enumerate((-0.1, -0.035, 0.035, 0.1)):                                                  # flames at the back of the firebox
        p.cyl(FLAME, (x, 0.142, 0.34 + 0.02 * (k % 2)), 0.028, 0.12 + 0.05 * (k % 2), n=6, top_radius=0.005)
    block(p, DARK, (-0.275, -0.233, 0.645), (0.275, 0.23, 0.7), r=0.045, bev=0.016, axis="z")          # top plate
    block(p, DARK, (-0.255, -0.215, 0.145), (0.255, 0.205, 0.185), r=0.035, bev=0.01, axis="z")        # base plate
    block(p, DARK, (-0.17, -0.232, 0.178), (0.17, -0.172, 0.215), r=0.012)                             # ash lip
    for sx in (-1, 1):
        for sy in (-1, 1):
            path = ((0.0, 0.232, 0.196, 0.028), (0.03, 0.225, 0.188, 0.018), (0.09, 0.19, 0.155, 0.022), (0.16, 0.195, 0.16, 0.042))
            skin(p, [ring("z", z, oval(sx * x, sy * y, r, r, n=6)) for z, x, y, r in path], BLACK)
    disc(p, BLACK, (0, 0.08, 1.235), 0.062, 1.11, n=10, axis="z")
    for z, radius, height in ((0.715, 0.09, 0.05), (1.28, 0.074, 0.04), (1.78, 0.074, 0.04)):
        disc(p, DARK, (0, 0.08, z), radius, height, n=10, axis="z")
    _stove_door(p)
    p.slot("Firebox", (0, -0.025, 0.283), (0.28, 0.27, 0.27))
    return p


def _pipe_to_wall(p, x, y0, z_from, z_to, y_wall, r):
    """A copper pipe up out of a tank, back (+Y) to the wall and into a flange there."""
    disc(p, COPPER, (x, y0, (z_from + z_to) / 2), r, z_to - z_from, n=6, axis="z")
    p.box(COPPER, (x, y0, z_to), (2.3 * r, 2.3 * r, 2.3 * r))
    disc(p, COPPER, (x, (y0 + y_wall - 0.003) / 2, z_to), r, y_wall - 0.003 - y0, n=6, axis="y")          # ends inside the flange
    disc(p, CHROME, (x, y_wall - 0.006, z_to), r * 2.2, 0.012, axis="y")


def _tank(p, colour, radius, bottom, top, n):
    """An upright pressure vessel with domed ends."""
    profile = ((bottom, radius * 0.6), (bottom + 0.05, radius), (top - 0.08, radius), (top - 0.02, radius * 0.75), (top, radius * 0.25))
    skin(p, [ring("z", z, oval(0, 0, r, r, n=n)) for z, r in profile], colour)


def boiler():
    p = prop("GH_Boiler_01")
    _tank(p, CREAM, 0.35, 0.08, 1.45, 12)
    for z in (0.32, 1.22):
        disc(p, DARK, (0, 0, z), 0.36, 0.05, n=12, axis="z")                                            # straps
    legs(p, DARK, (-0.2, 0.2), (-0.2, 0.2), 0.12, 0.03)
    _pipe_to_wall(p, 0.15, 0.1, 1.38, 1.85, 0.42, 0.035)
    _pipe_to_wall(p, -0.12, 0.1, 1.38, 1.65, 0.42, 0.03)
    block(p, DARK, (-0.13, -0.36, 0.68), (0.13, -0.32, 1.02), r=0.03)                                   # burner control box
    disc(p, CREAM, (0, -0.362, 0.93), 0.05, 0.012, n=10, axis="y")                                      # gauge
    p.box(BLACK, (0.012, -0.3695, 0.942), (0.008, 0.004, 0.038))
    for x in (-0.05, 0.05):
        disc(p, BLACK, (x, -0.367, 0.76), 0.025, 0.022, axis="y")
    return p


def water_heater():
    p = prop("GH_WaterHeater_01")
    _tank(p, WHITE, 0.26, 0.09, 1.25, 12)
    legs(p, BLACK, (-0.15, 0.15), (-0.15, 0.15), 0.12, 0.022)
    _pipe_to_wall(p, -0.1, 0.0, 1.2, 1.5, 0.33, 0.025)
    _pipe_to_wall(p, 0.1, 0.0, 1.2, 1.35, 0.33, 0.025)
    block(p, BLACK, (-0.08, -0.275, 0.24), (0.08, -0.24, 0.38), r=0.02)                                 # thermostat
    disc(p, WHITE, (0, -0.277, 0.31), 0.03, 0.012, axis="y")
    p.box(BLACK, (0, -0.265, 0.85), (0.12, 0.016, 0.17))                                               # rating plate
    disc(p, COPPER, (0.265, 0.0, 1.02), 0.022, 0.05, n=6, axis="x")                                     # relief valve and drop pipe
    disc(p, COPPER, (0.278, 0.0, 0.66), 0.014, 0.74, n=6, axis="z")
    return p


def radiator():
    p = prop("GH_Radiator_01")
    for k in range(10):
        x = -0.45 + 0.1 * k
        slab(p, WHITE, rrect(x - 0.037, x + 0.037, 0.05, 0.68, 0.035, seg=1), "y", -0.05, 0.05, bev=0.016)
    for z in (0.13, 0.6):
        disc(p, WHITE, (0, 0, z), 0.022, 0.96, n=6, axis="x")
    disc(p, CHROME, (0.493, 0, 0.13), 0.028, 0.016, axis="x")                                           # valve
    for x in (-0.35, 0.35):                                                                             # feet
        p.box(WHITE, (x, 0, 0.031), (0.05, 0.06, 0.062))
        p.box(WHITE, (x, 0, 0.006), (0.06, 0.13, 0.012))
    return p


def air_conditioner():
    """A window unit: rounded cream case, a louvred front, a control strip with two knobs."""
    p = prop("GH_AirConditioner_01")
    block(p, CREAM, (-0.3, -0.21, -0.2), (0.3, 0.233, 0.2), r=0.03, bev=0.012)
    frame(p, CREAM, rrect(-0.29, 0.29, -0.19, 0.19, 0.025, seg=1), rrect(-0.26, 0.26, -0.16, 0.085, 0.015, seg=1), "y", -0.225, -0.205)
    p.box(DARK, (0, -0.212, -0.0375), (0.53, 0.004, 0.255))
    for k in range(5):
        p.box(CREAM, (0, -0.219, -0.135 + 0.048 * k), (0.53, 0.012, 0.016), rot=(25, 0, 0))
    p.box("fabric_grey", (-0.05, -0.227, 0.135), (0.36, 0.006, 0.06))
    for x in (0.18, 0.235):
        disc(p, DARK, (x, -0.232, 0.135), 0.022, 0.016, axis="y")
    for side in (-0.302, 0.302):
        for k in range(4):
            p.box(DARK, (side, -0.04 + 0.06 * k, -0.02), (0.006, 0.022, 0.24))
    return p
