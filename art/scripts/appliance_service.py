"""Games, drinks, lab, office and cupboard equipment (household.py, office.py and interactive.py register them). Parts and sizes are in
docs/assets/briefs/appliances-fixtures.md."""

from appliance_kit import (hang, BLACK, CHROME, DARK, DOOR, WHITE, barrel, block, disc, frame, inset, knuckles, oval, painted, pane, prop, ring,
                           rrect, shell, side_door, skin)
import props_lib

RED = "cloth_red"
BLUE = "label_blue"
AMBER = "glow_amber"
CYAN = "glow_cyan"
GLOW_RED = "glow_red"
OFFICE = "office_dark"
TRIM = "office_grey"
CREAM = "enamel_cream"
WALNUT = "wood_dark"
SCREEN = "screen"
PAPER = "paper"
COIN = "CoinSlot"


def _coin(p, x, y, z):
    """A coin plate on a front face at y, its slot, and the marker a game puts the coin at."""
    block(p, CHROME, (x - 0.035, y - 0.012, z - 0.05), (x + 0.035, y, z + 0.05), r=0.008, bev=0.003)
    p.box(BLACK, (x, y - 0.0125, z + 0.012), (0.008, 0.003, 0.04))
    p.slot(COIN, (x, y - 0.02, z), (0.03, 0.02, 0.05))


# ===== Vending, coffee, cooler ====================================================================================
def _display_cans(p, z):
    """A row of sample cans at the very front of a shelf, ahead of the slot a game fills."""
    for k, colour in enumerate((RED, BLUE, "paint_yellow", "tractor_green")):
        x = -0.27 + 0.12 * k
        disc(p, colour, (x, -0.337, z + 0.064), 0.05, 0.128, n=6, axis="z")
        p.box(CHROME, (x, -0.337, z + 0.133), (0.052, 0.052, 0.012))                      # the pull-tab end


def vending_machine(a=0.0):
    p = prop("GI_VendingMachine_01")
    shell(p, RED, DARK, rrect(-0.425, 0.425, 0.0, 1.9, 0.03), rrect(-0.395, 0.395, 0.03, 1.87, 0.01), -0.4, 0.4, 0.36)
    for k, z in enumerate((0.55, 0.85, 1.15, 1.45)):
        p.box(CHROME, (-0.11, -0.012, z - 0.0005), (0.575, 0.754, 0.015))
        _display_cans(p, z + 0.007)
        p.slot(f"Row{k + 1}", (-0.1, 0, z + 0.0075), (0.5, 0.55, 0.27))
    p.box(RED, (0.29, -0.392, 0.94), (0.21, 0.014, 1.86))                                  # the column of buttons and coins
    p.box(RED, (-0.105, -0.392, 1.785), (0.58, 0.014, 0.17))                               # header
    p.box(CYAN, (-0.105, -0.403, 1.79), (0.5, 0.008, 0.1))                                 # lit sign
    p.box(RED, (-0.105, -0.392, 0.4025), (0.58, 0.014, 0.195))                                # above the flap
    p.box(RED, (-0.345, -0.392, 0.175), (0.1, 0.014, 0.29))
    p.box(RED, (0.14, -0.392, 0.175), (0.09, 0.014, 0.29))
    block(p, BLACK, (0.22, -0.415, 1.2), (0.37, -0.399, 1.45), r=0.012, bev=0.004)
    for col in range(2):
        for row in range(4):
            p.box(CHROME, (0.265 + 0.06 * col, -0.417, 1.24 + 0.055 * row), (0.04, 0.006, 0.035))
    p.box(SCREEN, (0.295, -0.403, 1.53), (0.14, 0.008, 0.06))
    _coin(p, 0.295, -0.399, 1.0)
    block(p, DARK, (0.24, -0.41, 0.66), (0.35, -0.398, 0.74), r=0.012, bev=0.003)          # change cup
    knuckles(p, DARK, "z", (-0.4105, -0.4155, 0), (0.512, 1.688), 0.0145, (0, 1, 0), 0.016)
    with side_door(p, DOOR, "left", -0.4105, -0.4155, 1.1, limit=100):
        window = rrect(-0.38, 0.13, 0.545, 1.655, 0.02)
        barrel(p, RED, "z", (-0.4105, -0.4155, 0), 0.512, 1.688, 0.0145)
        frame(p, RED, rrect(-0.4105, 0.175, 0.512, 1.688, 0.008), window, "y", -0.43, -0.401)
        pane(p, "y", -0.415, inset(window, -0.004))
        block(p, CHROME, (0.14, -0.455, 0.95), (0.165, -0.44, 1.25), r=0.006)
        for z in (0.975, 1.225):
            p.box(CHROME, (0.1525, -0.437, z), (0.018, 0.016, 0.02))
    knuckles(p, CHROME, "x", (0, -0.4145, 0.303), (-0.28, 0.08), 0.0135, (0, 1, 0), 0.016)
    with p.part("Flap", pivot=(-0.1, -0.4145, 0.303), axis="x", limit=-60):
        barrel(p, BLACK, "x", (0, -0.4145, 0.303), -0.28, 0.08, 0.0135)
        block(p, BLACK, (-0.28, -0.428, 0.034), (0.08, -0.401, 0.303), r=0.006)
        p.box(CHROME, (-0.1, -0.432, 0.075), (0.2, 0.01, 0.02))
    block(p, DARK, (-0.29, -0.36, 0.028), (0.09, -0.1, 0.045), r=0.008, axis="z")          # the tray the drinks land in
    p.slot("Tray", (-0.1, -0.25, 0.046), (0.3, 0.2, 0.2))
    hang(p, a)
    return p


def coffee_machine():
    """A drip coffee maker: tower, overhanging head with a swing-out filter basket, a glass carafe that slides off its plate."""
    p = prop("GH_CoffeeMachine_01")
    block(p, BLACK, (-0.15, -0.165, 0.0), (0.15, 0.175, 0.045), r=0.04, bev=0.012, axis="z")
    block(p, BLACK, (-0.14, 0.035, 0.04), (0.14, 0.175, 0.36), r=0.035, axis="z")
    block(p, BLACK, (-0.14, -0.15, 0.3), (0.14, 0.175, 0.405), r=0.04, bev=0.012, axis="z")
    block(p, DARK, (-0.15, -0.155, 0.4), (0.15, 0.175, 0.43), r=0.04, axis="z")
    disc(p, DARK, (0, -0.06, 0.05), 0.078, 0.012, n=12, axis="z")                           # warming plate
    p.box("fabric_grey", (0, 0.033, 0.18), (0.19, 0.008, 0.18))
    for k in range(4):                                                                      # water level marks
        p.box(CHROME, (0.142, 0.1, 0.12 + 0.05 * k), (0.005, 0.03, 0.008))
    p.box(GLOW_RED, (0.085, -0.152, 0.35), (0.022, 0.006, 0.022))
    for x in (-0.085, -0.04):
        p.box(CHROME, (x, -0.152, 0.35), (0.028, 0.006, 0.028))
    disc(p, DARK, (-0.072, -0.06, 0.2995), 0.009, 0.002, n=10, axis="z")                     # the basket's pivot
    with p.part("Basket", pivot=(-0.072, -0.06, 0.282), axis="z", limit=-90):
        disc(p, DARK, (-0.072, -0.06, 0.28), 0.008, 0.036, n=10, axis="z")
        p.box(DARK, (-0.063, -0.06, 0.28), (0.018, 0.016, 0.03))
        profile = ((0.262, 0.045), (0.298, 0.07), (0.298, 0.062), (0.27, 0.05))
        skin(p, [ring("z", z, oval(0, -0.06, r, r, n=10)) for z, r in profile], DARK)
        p.box(BLACK, (0, -0.134, 0.28), (0.03, 0.036, 0.018))
    p.slot("Filter", (0, -0.06, 0.271), (0.064, 0.064, 0.026), part="Basket")
    with p.part("Carafe", pivot=(0, -0.06, 0.06), kind="slide", axis="y", limit=-0.2):
        jug = ((0.0575, 0.055), (0.075, 0.072), (0.14, 0.07), (0.185, 0.045), (0.2, 0.048))
        skin(p, [ring("z", z, oval(0, -0.06, r, r, n=12)) for z, r in jug], "clear_glass")
        brew = ((0.061, 0.0575), (0.076, 0.071), (0.125, 0.0695))                               # the coffee in the pot
        skin(p, [ring("z", z, oval(0, -0.06, r, r, n=10)) for z, r in brew], "fabric_brown")
        disc(p, BLACK, (0, -0.06, 0.208), 0.05, 0.018, n=12, axis="z")
        p.box(BLACK, (0.075, -0.06, 0.19), (0.055, 0.022, 0.016))
        p.box(BLACK, (0.095, -0.06, 0.135), (0.018, 0.022, 0.11))
        p.box(BLACK, (0.08, -0.06, 0.09), (0.03, 0.022, 0.016))
    p.slot("Cup", (0, -0.06, 0.057), (0.12, 0.12, 0.19))
    return p


def cooler(a=0.0):
    """A hard-sided picnic cooler: ribbed blue tub, white liner, lid with a raised top, side grips and a front latch."""
    p = prop("GI_Cooler_01")
    outline = rrect(-0.35, 0.35, -0.2, 0.2, 0.055)
    hole = rrect(-0.31, 0.31, -0.16, 0.16, 0.025)
    skin(p, [ring("z", 0.0, inset(outline, 0.03)), ring("z", 0.035, inset(outline, 0.012)), ring("z", 0.37, outline),
             ring("z", 0.398, outline), ring("z", 0.398, hole), ring("z", 0.04, hole)],
         ["truck_blue"] * 3 + ["paint_white", "paint_white", "truck_blue", "paint_white"])
    for x in (-0.364, 0.364):
        block(p, DARK, (x - 0.018, -0.08, 0.285), (x + 0.018, 0.08, 0.325), r=0.012, axis="z")
    knuckles(p, DARK, "x", (0, 0.187, 0.413), (-0.35, 0.35), 0.013, (0, 0, -1), 0.018, length=0.0055)
    with p.part("Lid", pivot=(0, 0.187, 0.413), axis="x", limit=-110):
        barrel(p, "paint_white", "x", (0, 0.187, 0.413), -0.35, 0.35, 0.013)
        lid = rrect(-0.35, 0.35, -0.212, 0.187, 0.008)
        skin(p, [ring("z", 0.401, lid), ring("z", 0.43, lid), ring("z", 0.444, inset(lid, 0.025)), ring("z", 0.46, inset(lid, 0.07))],
             "paint_white")
        block(p, CHROME, (-0.04, -0.224, 0.39), (0.04, -0.21, 0.43), r=0.006)
    p.slot("Inside", (0, 0, 0.042), (0.6, 0.3, 0.34))
    hang(p, a)
    return p


# ===== Cupboards ==================================================================================================
def fuse_box(a=0.0):
    p = prop("GI_FuseBox_01")
    shell(p, DARK, "fabric_grey", rrect(-0.2, 0.2, -0.25, 0.25, 0.012), rrect(-0.18, 0.18, -0.23, 0.23, 0.008), -0.05, 0.05, 0.036)
    p.box(CHROME, (0, 0.033, 0.05), (0.05, 0.006, 0.3))                                    # the bus bar
    for k in range(10):
        x, z = -0.065 if k % 2 == 0 else 0.065, 0.17 - (k // 2) * 0.062
        p.box(BLACK, (x, 0.012, z), (0.07, 0.05, 0.045))
        p.box("paint_white" if k else RED, (x, -0.02, z), (0.028, 0.016, 0.018))
    knuckles(p, CHROME, "z", (-0.193, -0.058, 0), (-0.236, 0.236), 0.007, (0, 1, 0), 0.009)
    with side_door(p, DOOR, "left", -0.193, -0.058, 0.0, limit=110):
        barrel(p, DARK, "z", (-0.193, -0.058, 0), -0.236, 0.236, 0.007)
        block(p, DARK, (-0.193, -0.065, -0.236), (0.2, -0.051, 0.236), r=0.006, bev=0.003)
        frame(p, DARK, rrect(-0.165, 0.165, -0.215, 0.215, 0.012), rrect(-0.14, 0.14, -0.19, 0.19, 0.01), "y", -0.072, -0.064, bev=0.003)
        label = [(0.015, -0.155), (0.105, -0.155), (0.105, -0.105), (0.015, -0.105)]        # warning label, a sticker
        painted(p, RED, label, [], lambda x, z: (x, -0.0655, z), (0, -1, 0), depth=(0, 0.001, 0))
        block(p, CHROME, (0.168, -0.098, -0.03), (0.186, -0.064, 0.03), r=0.005, bev=0.002)
    p.slot("Inside", (0, 0, -0.23), (0.3, 0.06, 0.1))
    hang(p, a)
    return p


# ===== Jukebox and arcade =========================================================================================
# ===== Lab and server =============================================================================================
def _bench_door(p, role, x, s, free):
    """A lab bench cupboard door hinged at x (s = -1 on its left, 1 on its right), reaching to `free`."""
    pivot = (x, -0.37, 0)
    knuckles(p, CHROME, "z", pivot, (0.155, 0.665), 0.009, (0, 1, 0), 0.012)
    with side_door(p, role, "left" if s < 0 else "right", x, -0.37, 0.41, limit=105):
        barrel(p, CHROME, "z", pivot, 0.155, 0.665, 0.009)
        block(p, CHROME, (min(x, free), -0.379, 0.156), (max(x, free), -0.361, 0.664), r=0.008, bev=0.003)
        p.box(BLACK, (free + 0.03 * s, -0.386, 0.56), (0.016, 0.016, 0.1))


def _bench_drawer(p, x0, x1):
    """The drawer over the left cupboard, out on its runners."""
    mid = (x0 + x1) / 2
    with p.part("Drawer", pivot=(mid, -0.37, 0.76), kind="slide", axis="y", limit=-0.27):
        block(p, CHROME, (x0 + 0.015, -0.379, 0.7), (x1 - 0.015, -0.361, 0.82), r=0.008, bev=0.003)
        p.box(BLACK, (mid, -0.386, 0.76), (0.16, 0.016, 0.016))
        p.box("fabric_grey", (mid, -0.03, 0.718), (x1 - x0 - 0.07, 0.662, 0.012))
        for x in (x0 + 0.041, x1 - 0.041):
            p.box("fabric_grey", (x, -0.03, 0.757), (0.012, 0.662, 0.07))
        p.box("fabric_grey", (mid, 0.295, 0.757), (x1 - x0 - 0.094, 0.012, 0.07))
    for x in (x0 + 0.025, x1 - 0.025):
        p.box(CHROME, (x, 0.0, 0.725), (0.018, 0.68, 0.016))                                # runners
    p.slot("Drawer", (mid, -0.05, 0.726), (x1 - x0 - 0.12, 0.5, 0.06), part="Drawer")


def _bench_carcass(p, x0, x1, top):
    """One cupboard carcass, open to the front behind its two doors."""
    shell(p, DARK, "fabric_grey", rrect(x0, x1, 0.1, top, 0.012, seg=1), rrect(x0 + 0.015, x1 - 0.015, 0.125, top - 0.015, 0.008, seg=1),
          -0.36, 0.38, 0.34, bev=0.006)
    block(p, BLACK, (x0 + 0.03, -0.31, 0.0), (x1 - 0.03, 0.35, 0.11), r=0.01, axis="z")
    mid = (x0 + x1) / 2
    side = "L" if x0 < 0 else "R"
    _bench_door(p, f"Door{side}1", x0 + 0.015, -1, mid - 0.004)
    _bench_door(p, f"Door{side}2", x1 - 0.015, 1, mid + 0.004)
    p.slot(f"Cabinet{side}", (mid, 0.0, 0.125), (x1 - x0 - 0.08, 0.6, 0.4))


def lab_bench():
    p = prop("GH_LabBench_01")
    _bench_carcass(p, -0.98, -0.36, 0.85)
    p.box("fabric_grey", (-0.67, 0.0, 0.692), (0.59, 0.68, 0.012))                          # the floor under the drawer
    _bench_drawer(p, -0.98, -0.36)
    _bench_carcass(p, 0.36, 0.98, 0.705)                                                    # open at the top, round the sink
    frame(p, DARK, rrect(0.36, 0.98, -0.36, 0.38, 0.012, seg=1), rrect(0.44, 0.82, -0.22, 0.24, 0.05, seg=1), "z", 0.85, 0.704, bev=0.001)
    block(p, CHROME, (0.375, -0.379, 0.7), (0.965, -0.359, 0.82), r=0.008, bev=0.003)       # the fixed front before the bowl
    p.box(DARK, (0, 0.36, 0.5), (0.74, 0.03, 0.7))
    frame(p, "fabric_grey", rrect(-1.02, 1.02, -0.42, 0.42, 0.02), rrect(0.46, 0.8, -0.2, 0.22, 0.05), "z", 0.91, 0.845, bev=0.01)
    bowl = rrect(0.46, 0.8, -0.2, 0.22, 0.05)
    skin(p, [ring("z", 0.706, inset(bowl, 0.012)), ring("z", 0.905, inset(bowl, -0.012)), ring("z", 0.905, inset(bowl, 0.012)), ring("z", 0.725, inset(bowl, 0.03))],
         [CHROME, CHROME, CHROME, DARK, DARK])                                                            # an open bowl with a floor
    disc(p, CHROME, (0.63, 0.29, 0.93), 0.035, 0.05, axis="z")
    disc(p, CHROME, (0.63, 0.29, 1.11), 0.018, 0.34, n=6, axis="z")
    block(p, CHROME, (0.612, 0.1, 1.265), (0.648, 0.31, 1.3), r=0.012)
    disc(p, CHROME, (0.63, 0.115, 1.235), 0.016, 0.07, n=6, axis="z")
    p.box(RED, (0.69, 0.29, 0.97), (0.09, 0.022, 0.018))
    return p


def server_rack():
    p = prop("GH_ServerRack_01")
    frame(p, BLACK, rrect(-0.3, 0.3, 0.0, 2.0, 0.015), rrect(-0.26, 0.26, 0.09, 1.93, 0.008), "y", -0.41, -0.37)
    for x in (-0.288, 0.288):
        p.box(BLACK, (x, 0.02, 1.0), (0.024, 0.79, 1.98))
    p.box(BLACK, (0, 0.402, 1.0), (0.56, 0.024, 1.98))
    for z in (0.045, 1.965):
        p.box(BLACK, (0, 0.02, z), (0.56, 0.76, 0.07))
    z = 0.12
    for k, units in enumerate((3, 2, 1, 2, 1, 1, 3, 1, 2, 1)):
        height = 0.075 * units
        if k != 5:                                                                          # one bay left empty
            _server(p, z, height, k)
        z += height + 0.022
    for x in (-0.248, 0.248):
        p.box(CHROME, (x, -0.385, 1.01), (0.02, 0.014, 1.84))
    return p


def _server(p, z, height, k):
    """One rack unit: a front plate, vents or drive bays, two handles and its lights."""
    mid = z + height / 2
    p.box(DARK, (0, -0.02, mid), (0.5, 0.7, height))
    p.box(DARK if k % 3 else CHROME, (0, -0.379, mid), (0.47, 0.018, height - 0.012))
    for x in (-0.215, 0.215):
        p.box(BLACK, (x, -0.397, mid), (0.018, 0.02, height * 0.6))
    for n in range(2):
        p.box(BLACK, (-0.11 + 0.13 * n, -0.39, mid), (0.11, 0.006, height * 0.55))
    for n in range(2 + k % 3):
        p.box(CYAN, (0.17 - 0.03 * n, -0.391, mid + height * 0.2), (0.016, 0.008, 0.012))


def microscope():
    p = prop("GH_Microscope_01")
    block(p, BLACK, (-0.09, -0.12, 0.0), (0.09, 0.12, 0.038), r=0.05, bev=0.012, axis="z")
    path = [(0.07, 0.035), (0.096, 0.09), (0.096, 0.2), (0.07, 0.265), (0.01, 0.272)]        # the curved arm, in (y, z)
    for (y0, z0), (y1, z1) in zip(path, path[1:]):
        props_lib.rod(p, BLACK, (0, y0, z0), (0, y1, z1), w=0.044, h=0.04)
    disc(p, DARK, (0, -0.02, 0.048), 0.034, 0.024, n=10, axis="z")                          # lamp
    disc(p, "glow_amber", (0, -0.02, 0.062), 0.024, 0.008, n=10, axis="z")
    frame(p, DARK, rrect(-0.072, 0.072, -0.09, 0.075, 0.012), rrect(-0.018, 0.018, -0.038, -0.002, 0.014), "z", 0.158, 0.14, bev=0.004)
    p.box(DARK, (0, 0.085, 0.149), (0.04, 0.04, 0.016))
    for x in (-0.045, 0.045):
        p.box(CHROME, (x, -0.02, 0.162), (0.012, 0.075, 0.006))
    disc(p, CHROME, (0, -0.01, 0.262), 0.04, 0.028, n=10, axis="z")                         # nose piece
    for x, y, length in ((0.0, -0.02, 0.07), (0.022, 0.0, 0.045), (-0.022, 0.0, 0.035)):
        disc(p, CHROME, (x, y, 0.25 - length / 2), 0.011, length, n=8, axis="z")
    props_lib.rod(p, BLACK, (0, 0.0, 0.268), (0, -0.052, 0.342), w=0.048)                    # head and eyepiece
    props_lib.rod(p, CHROME, (0, -0.05, 0.34), (0, -0.072, 0.362), w=0.03)
    props_lib.rod(p, BLACK, (0, -0.069, 0.359), (0, -0.078, 0.368), w=0.036)
    for x in (-0.042, 0.042):
        disc(p, CHROME, (x, 0.094, 0.12), 0.026, 0.04, n=8, axis="x")
    return p


# ===== Office =====================================================================================================
def _paper_tray(p, role, z0, z1, depth, limit, width, y_front, slot_h):
    """A paper drawer: front with a grip, a shallow box and its marker."""
    mid, hw = y_front + depth / 2, width / 2
    with p.part(role, pivot=(0, y_front, (z0 + z1) / 2), kind="slide", axis="y", limit=limit):
        block(p, TRIM, (-hw, y_front - 0.012, z0 + 0.003), (hw, y_front + 0.006, z1 - 0.003), r=0.008, bev=0.003)
        p.box(BLACK, (0, y_front - 0.013, z1 - 0.025), (width * 0.3, 0.004, 0.018))
        p.box(OFFICE, (0, mid, z0 + 0.012), (width - 0.05, depth - 0.02, 0.01))
        for x in (-hw + 0.03, hw - 0.03):
            p.box(OFFICE, (x, mid, z0 + 0.035), (0.01, depth - 0.02, 0.045))
        p.box(OFFICE, (0, y_front + depth - 0.015, z0 + 0.035), (width - 0.07, 0.01, 0.045))
    for x in (-hw + 0.045, hw - 0.045):                                                 # runners under the tray
        p.box(CHROME, (x, mid, z0 + 0.003), (0.012, depth - 0.02, 0.0065))
    p.slot(role, (0, mid, z0 + 0.018), (width - 0.08, depth - 0.05, slot_h), part=role)


def copier():
    p = prop("GO_Copier_01")
    bays = ((0.06, 0.245), (0.263, 0.467), (0.485, 0.7))
    shell(p, WHITE, TRIM, rrect(-0.325, 0.325, 0.04, 0.72, 0.014), rrect(-0.3, 0.3, 0.06, 0.7, 0.006), -0.35, 0.35, 0.31)
    for z in (0.254, 0.476):
        p.box(WHITE, (0, -0.012, z), (0.62, 0.664, 0.018))
    for k, (z0, z1) in enumerate(bays):
        _paper_tray(p, f"Tray{k + 1}", z0, z1, 0.6, -0.35, 0.59, -0.35, 0.05)
    for x in (-0.27, 0.27):
        for y in (-0.3, 0.3):
            disc(p, BLACK, (x, y, 0.022), 0.028, 0.044, axis="z")
    block(p, TRIM, (-0.325, -0.35, 0.715), (0.325, 0.35, 0.92), r=0.025, bev=0.012)
    p.box(OFFICE, (0, -0.353, 0.75), (0.62, 0.008, 0.028))
    frame(p, OFFICE, rrect(-0.3, 0.3, -0.25, 0.27, 0.012), rrect(-0.28, 0.28, -0.23, 0.25, 0.008), "z", 0.924, 0.915, bev=0.003)
    p.box("glass", (0, 0.01, 0.9215), (0.57, 0.49, 0.004))
    p.box(DARK, (0, 0.326, 0.922), (0.6, 0.04, 0.004))                                     # the hinge rail
    knuckles(p, DARK, "x", (0, 0.326, 0.95), (-0.318, 0.318), 0.024, (0, 0, -1), 0.032, length=0.0065)
    with p.part("Lid", pivot=(0, 0.326, 0.95), axis="x", limit=-80):
        barrel(p, WHITE, "x", (0, 0.326, 0.95), -0.318, 0.318, 0.024)
        block(p, WHITE, (-0.318, -0.255, 0.926), (0.318, 0.326, 0.974), r=0.008, bev=0.01, axis="z")
        p.box(TRIM, (0, 0.04, 0.978), (0.5, 0.45, 0.008))
    panel = [(-0.372, 0.86), (-0.372, 0.875), (-0.3, 0.945), (-0.262, 0.945), (-0.262, 0.91), (-0.35, 0.83)]
    skin(p, [ring("x", x, panel) for x in (-0.02, 0.31)], OFFICE)
    p.box(SCREEN, (0.1, -0.338, 0.913), (0.15, 0.07, 0.008), rot=(44, 0, 0))
    p.box(CYAN, (0.1, -0.341, 0.917), (0.11, 0.045, 0.006), rot=(44, 0, 0))
    for x, colour in ((0.22, "glow_green"), (0.265, RED)):
        p.box(colour, (x, -0.34, 0.915), (0.028, 0.028, 0.012), rot=(44, 0, 0))
    block(p, TRIM, (-0.541, -0.18, 0.735), (-0.32, 0.18, 0.755), r=0.02, axis="z")          # output tray
    p.box(TRIM, (-0.528, 0.0, 0.775), (0.012, 0.3, 0.03))
    p.box(PAPER, (-0.43, 0.0, 0.758), (0.19, 0.27, 0.006))
    p.slot("Glass", (0, 0.01, 0.924), (0.45, 0.33, 0.003))
    return p


def printer_desktop():
    p = prop("GO_Printer_Desktop_01")
    shell(p, OFFICE, BLACK, rrect(-0.21, 0.21, 0.0, 0.22, 0.02), rrect(-0.19, 0.19, 0.016, 0.085, 0.012), -0.19, 0.19, 0.17, bev=0.012)
    _paper_tray(p, "Tray", 0.014, 0.083, 0.3, -0.14, 0.372, -0.19, 0.03)
    p.box(BLACK, (-0.06, -0.192, 0.125), (0.22, 0.006, 0.016))
    p.box(SCREEN, (0.12, -0.192, 0.155), (0.11, 0.008, 0.055))
    p.box(CYAN, (0.12, -0.196, 0.155), (0.085, 0.004, 0.032))
    p.box("glow_green", (0.155, -0.192, 0.105), (0.016, 0.008, 0.016))
    frame(p, TRIM, rrect(-0.17, 0.17, -0.12, 0.13, 0.012, seg=1), rrect(-0.15, 0.15, -0.1, 0.11, 0.006, seg=1), "z", 0.2215, 0.219, bev=0.0005)
    p.box("glass", (0, 0.005, 0.2204), (0.3, 0.21, 0.001))                                  # the scanner glass under the cover
    knuckles(p, DARK, "x", (0, 0.175, 0.237), (-0.2, 0.2), 0.015, (0, 0, -1), 0.02, length=0.009)
    with p.part("Cover", pivot=(0, 0.175, 0.237), axis="x", limit=-70):
        barrel(p, TRIM, "x", (0, 0.175, 0.237), -0.2, 0.2, 0.015)
        block(p, TRIM, (-0.2, -0.15, 0.222), (0.2, 0.175, 0.252), r=0.01, bev=0.008, axis="z")
        p.box(BLACK, (0, 0.03, 0.253), (0.3, 0.22, 0.004))                                  # the output well
        p.box(PAPER, (0, 0.012, 0.267), (0.21, 0.28, 0.004), rot=(5, 0, 0))
        p.box(TRIM, (0, 0.158, 0.271), (0.22, 0.02, 0.042))
    return p


def water_cooler():
    p = prop("GO_WaterCooler_01")
    shell(p, WHITE, TRIM, rrect(-0.16, 0.16, 0.02, 0.95, 0.025), rrect(-0.14, 0.14, 0.045, 0.56, 0.008), -0.17, 0.17, 0.14, bev=0.012)
    block(p, OFFICE, (-0.15, -0.16, 0.0), (0.15, 0.16, 0.03), r=0.02, axis="z")
    block(p, OFFICE, (-0.165, -0.175, 0.945), (0.165, 0.175, 0.975), r=0.035, axis="z")
    knuckles(p, CHROME, "z", (0.1465, -0.1805, 0), (0.052, 0.553), 0.0095, (0, 1, 0), 0.0105)
    with side_door(p, DOOR, "right", 0.1465, -0.1805, 0.31, limit=105):
        barrel(p, TRIM, "z", (0.1465, -0.1805, 0), 0.052, 0.553, 0.0095)
        block(p, TRIM, (-0.14, -0.19, 0.052), (0.1465, -0.171, 0.553), r=0.004, bev=0.003)
        p.box(CHROME, (-0.105, -0.199, 0.45), (0.018, 0.02, 0.11))
    block(p, OFFICE, (-0.15, -0.182, 0.58), (0.15, -0.166, 0.925), r=0.02, bev=0.004)        # tap panel
    for x, colour, light in ((-0.06, RED, GLOW_RED), (0.06, BLUE, CYAN)):
        block(p, colour, (x - 0.022, -0.232, 0.81), (x + 0.022, -0.18, 0.855), r=0.01)
        disc(p, CHROME, (x, -0.215, 0.793), 0.01, 0.036, n=6, axis="z")
        p.box(light, (x, -0.184, 0.885), (0.018, 0.006, 0.018))
    block(p, CHROME, (-0.12, -0.262, 0.655), (0.12, -0.18, 0.678), r=0.02, axis="z")
    p.box(BLACK, (0, -0.222, 0.68), (0.19, 0.062, 0.006))
    jug = ((0.975, 0.05), (1.01, 0.05), (1.07, 0.13), (1.12, 0.15), (1.25, 0.147), (1.26, 0.15), (1.42, 0.15), (1.47, 0.125), (1.49, 0.07))
    skin(p, [ring("z", z, oval(0, 0, r, r, n=14)) for z, r in jug], "clear_glass")
    water = ((0.99, 0.049), (1.015, 0.049), (1.07, 0.129), (1.12, 0.149), (1.24, 0.146))            # against the glass
    skin(p, [ring("z", z, oval(0, 0, r, r, n=14)) for z, r in water], "clear_water")
    skin(p, [ring("z", z, oval(0, 0, 0.153, 0.153, n=14)) for z in (1.32, 1.41)], "label_white")
    p.slot("Inside", (0, 0, 0.046), (0.26, 0.28, 0.5))
    p.slot("Cup", (0, -0.222, 0.684), (0.08, 0.06, 0.1))
    return p


def shredder():
    p = prop("GO_Shredder_01")
    shell(p, BLACK, OFFICE, rrect(-0.19, 0.19, 0.0, 0.5, 0.018), rrect(-0.172, 0.172, 0.018, 0.482, 0.008), -0.13, 0.13, 0.112)
    with p.part("Bin", pivot=(0, -0.13, 0.25), kind="slide", axis="y", limit=-0.17):
        frame(p, BLACK, rrect(-0.168, 0.168, 0.022, 0.478, 0.012), rrect(-0.055, 0.055, 0.1, 0.4, 0.035), "y", -0.145, -0.128, bev=0.005)
        pane(p, "y", -0.137, rrect(-0.059, 0.059, 0.096, 0.404, 0.035))
        p.box(TRIM, (0, -0.152, 0.44), (0.12, 0.018, 0.022))
        p.box(OFFICE, (0, -0.012, 0.033), (0.32, 0.232, 0.012))
        for x in (-0.154, 0.154):
            p.box(OFFICE, (x, -0.012, 0.22), (0.012, 0.232, 0.36))
        p.box(OFFICE, (0, 0.098, 0.22), (0.296, 0.012, 0.36))
        for x, y, z, turn in ((-0.07, -0.05, 0.045, 20), (0.05, 0.02, 0.045, -35), (0.01, -0.02, 0.055, 70), (-0.03, 0.05, 0.045, -10)):
            p.box(PAPER, (x, y, z), (0.14, 0.018, 0.012), rot=(0, 0, turn))
    for x in (-0.12, 0.12):                                                             # the bin's runners
        p.box(CHROME, (x, -0.012, 0.0225), (0.014, 0.232, 0.0085))
    block(p, OFFICE, (-0.2, -0.15, 0.5), (0.2, 0.15, 0.6), r=0.035, bev=0.016, axis="z")
    p.box(BLACK, (0, 0.0, 0.602), (0.3, 0.022, 0.006))
    p.box(PAPER, (0, 0.0, 0.655), (0.21, 0.004, 0.11))
    block(p, TRIM, (-0.11, -0.163, 0.53), (0.11, -0.145, 0.575), r=0.012)
    p.box("glow_green", (0.08, -0.165, 0.552), (0.018, 0.006, 0.018))
    p.slot("Bin", (0, -0.02, 0.08), (0.28, 0.2, 0.3), part="Bin")
    return p
