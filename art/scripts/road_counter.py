"""Counter machines of the roadside theme. Fronts face -Y, origin mid-base. Brief: docs/assets/briefs/roadside.md (E).

The food, cups and small things are in road_tableware.py. Each function's docstring lists its parts (size, place, what carries them)
and its paint sections (swatch -> name). Moving parts touch what carries them by a third of a millimeter at most.
"""

from math import cos, pi, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

import appliance_kit as kit
import fresh_lib as lib
import road_lib as road
from road_tableware import SINK, coffee_pot, cup, turn

CHROME, BLACK, BODY = "metal_galv", "black", "trailer_teal"
STEEL_DARK, TRIM, GLASS, PAPER = "metal_dark", "office_grey", "clear_glass", "paper"
COFFEE, RED, WHITE, BRASS = "dark_brown", "label_red", "paint_white", "copper"
BROWN_GLASS = "clear_brown"


def rod(p, colour, a, b, radius, n=6):
    lib.rod(p, colour, a, b, radius, n=n)


def ball(p, colour, at, r, n=8):
    x, y, z = at
    turn(p, colour, [(-r, r * 0.45), (-r * 0.5, r * 0.88), (r * 0.5, r * 0.88), (r, r * 0.45)], (x, y), n=n, z=z)


def box(p, colour, lo, hi, r=0.006, bev=0.002, axis="z"):
    kit.block(p, colour, lo, hi, r=r, bev=bev, axis=axis)


def glass(p, axis, at, outline):
    """A thin closed pane."""
    kit.slab(p, GLASS, outline, axis, at - 0.0015, at + 0.0015, bev=0.0005)


def on_front(p, colour, outline, marks, y, thick=0.003):
    """A plate with its markings in it on a face looking towards -Y: its front at y - 0.0006, its back inside the body."""
    road.card(p, colour, outline, marks, road.face_front(y - 0.0006), road.FRONT, (0, thick, 0))


def on_top(p, colour, outline, marks, z, thick=0.003):
    """The same lying on a face that looks up, at z."""
    kit.painted(p, colour, outline, marks, lambda u, v: (u, v, z + 0.0006), (0, 0, 1), depth=(0, 0, -thick))


# ===== Milkshake mixers =============================================================================================
FRONT_Y = -0.02                                       # the spindles' line
CUP_LOW, CUP_DROP = 0.135, 0.0915


def _head(p, x):
    """A motor head: an enamel bullet with a vented chrome cap, a switch, and the spindle with two agitators under it."""
    at = (x, FRONT_Y)
    turn(p, BODY, [(0.352, 0.022), (0.37, 0.044), (0.448, 0.047), (0.465, 0.042)], at, n=8)
    turn(p, "siding_grey", [(0.374, 0.046), (0.382, 0.05), (0.394, 0.047)], at, n=8)
    turn(p, "siding_grey", [(0.463, 0.0425), (0.495, 0.035), (0.518, 0.012)], at, n=10, flute=0.9)
    road.pill(p, BLACK, (x, FRONT_Y - 0.04, 0.428), (x, FRONT_Y - 0.064, 0.428), 0.01, n=6)
    turn(p, "hair_grey", [(0.334, 0.013), (0.356, 0.018)], at, n=8)
    rod(p, "hair_grey", (x, FRONT_Y, 0.199), (x, FRONT_Y, 0.34), 0.0045, n=5)
    for z, r in ((0.2, 0.019), (0.232, 0.013)):
        turn(p, "hair_grey", [(z - 0.003, r), (z + 0.003, r)], at, n=6, flute=0.6)


def _cup(p, x, role):
    """A hollow steel cup round one spindle, against its rest; it slides down off the spindle onto the base."""
    at = (x, FRONT_Y)
    with p.part(role, pivot=(x, FRONT_Y, CUP_LOW), kind="slide", axis="z", limit=-CUP_DROP):
        turn(p, CHROME, [(0, 0.028), (0.007, 0.032), (0.05, 0.045), (0.15, 0.045), (0.15, 0.042), (0.05, 0.0415),
                         (0.009, 0.028)], at, n=10, z=CUP_LOW, phase=pi / 2)


def _rest(p, x, spine_x):
    """The fork the cup leans on, on an arm from the spine."""
    rod(p, "fur_grey", (spine_x, 0.07, 0.216), (x, FRONT_Y + 0.052, 0.216), 0.006, n=5)
    box(p, "fur_grey", (x - 0.017, FRONT_Y + 0.04497, 0.2), (x + 0.017, FRONT_Y + 0.061, 0.232), r=0.004)


def _mixer(name, spindles, base, pad, spine_w):
    p = kit.prop(name)
    road.rounded_slab(p, BODY, kit.rrect(-base, base, -0.085, 0.115, 0.05, 0.03, seg=2), "z", 0.0, 0.04, 0.014)
    kit.slab(p, TRIM, kit.rrect(-pad, pad, -0.07, 0.03, 0.03, seg=2), "z", 0.036, 0.043, bev=0.002)
    road.rounded_slab(p, BODY, kit.rrect(-spine_w, spine_w, 0.035, 0.385, 0.015, 0.03, seg=1), "y", 0.06, 0.105, 0.012)
    kit.painted(p, TRIM, road.rect(-0.012, 0.07, 0.012, 0.33), [], road.face_front(0.059), road.FRONT, depth=(0, 0.004, 0))
    wide = base - 0.012
    road.rounded_slab(p, BODY, kit.rrect(-wide, wide, 0.357, 0.425, 0.025, seg=1), "y", 0.005, 0.105, 0.012)
    road.ribbed_band(p, TRIM, kit.rrect(-wide - 0.003, wide + 0.003, 0.002, 0.108, 0.022, seg=1), 0.372, 0.382, depth=0.002,
                     ribs=0)
    for role, x in spindles:
        _head(p, x)
        _rest(p, x, x * 0.3)
        _cup(p, x, role)
    p.trait("power", "noisy")
    return p


def mixer_triple():
    """A three-spindle milkshake mixer: cast base, spine slab, head beam with three motor heads, spindles with agitators, a rest per
    spindle, and Cup_1..3 that slide down off their spindles onto the base.

    Paint sections: trailer_teal -> Stand and heads; office_grey -> Trim; siding_grey -> Motor caps; hair_grey -> Spindles;
    fur_grey -> Cup rests; metal_galv -> Cups; black -> Switches
    """
    return _mixer("RS_MilkshakeMixer_01", [(f"Cup_{i}", x) for i, x in enumerate((-0.106, 0.0, 0.106), 1)], 0.16, 0.138, 0.06)


def mixer_single():
    """The one-spindle mixer: a narrow base and one head, Cup sliding down off its spindle.

    Paint sections: trailer_teal -> Stand and heads; office_grey -> Trim; siding_grey -> Motor caps; hair_grey -> Spindles;
    fur_grey -> Cup rests; metal_galv -> Cups; black -> Switches
    """
    return _mixer("RS_MilkshakeMixer_02", [("Cup", 0.0)], 0.078, 0.06, 0.036)


# ===== Coffee =======================================================================================================
def _warmer(p, y, z):
    turn(p, BLACK, [(0, 0.07), (0.005, 0.068)], (0.0, y), n=14, z=z - SINK)


def _basket(p):
    """The filter basket in its runners under the head; it slides out to the front."""
    for side in (-1, 1):
        box(p, STEEL_DARK, (min(side * 0.066, side * 0.082), -0.14, 0.276), (max(side * 0.066, side * 0.082), 0.02, 0.2833), r=0.001,
            bev=0.0006)
        box(p, STEEL_DARK, (min(side * 0.073, side * 0.082), -0.139, 0.282), (max(side * 0.073, side * 0.082), 0.019, 0.2905),
            r=0.001, bev=0.0006)
    with p.part("Basket", pivot=(0, -0.07, 0.29), kind="slide", axis="y", limit=-0.16):
        turn(p, "rubber", [(0.222, 0.026), (0.23, 0.044), (0.283, 0.064), (0.283, 0.072), (0.2897, 0.072), (0.2897, 0.058),
                        (0.234, 0.038)], (0.0, -0.07), n=16)
        turn(p, "leather_brown", [(0.234 - SINK, 0.037), (0.262, 0.048)], (0.0, -0.07), n=16)
        lib.sweep(p, "rubber", [(0, -0.12, 0.262), (0, -0.165, 0.262), (0, -0.195, 0.256)], [0.009, 0.011, 0.012], n=6)


def brewer():
    """A two-burner coffee brewer. Base deck 0.42 x 0.44 with the lower warmer; back column; head over the basket with the upper
    warmer; switches on the head; Basket in runners; Pot_1 on the lower warmer (black handle), Pot_2 on top (orange).

    Paint sections: metal_galv -> Body; black -> Warmers; rubber -> Filter basket; metal_dark -> Runners and trim; label_red ->
    Lower switch; glow_green -> Upper switch; clear_glass -> Pot necks; clear_brown -> Pot bowls; dark_brown -> Coffee;
    shoe_black -> Regular handle; food_orange -> Decaf handle; leather_brown -> Grounds; paint_white ->
    Panel marks
    """
    p = kit.prop("RS_CoffeeBrewer_01")
    road.rounded_slab(p, CHROME, kit.rrect(-0.21, 0.21, -0.22, 0.22, 0.04, seg=2), "z", 0.0, 0.05, 0.012)
    road.rounded_slab(p, CHROME, kit.rrect(-0.19, 0.19, 0.049, 0.296, 0.001, 0.02, seg=2), "y", 0.065, 0.21, 0.01)
    road.rounded_slab(p, CHROME, kit.rrect(-0.2, 0.2, 0.29, 0.36, 0.01, 0.02, seg=2), "y", -0.15, 0.215, 0.012)
    on_front(p, STEEL_DARK, road.rect(-0.16, 0.308, 0.16, 0.344),
             [(RED, road.circle(-0.12, 0.326, 0.011, 8)), ("glow_green", road.circle(-0.085, 0.326, 0.011, 8)),
              (WHITE, road.rect(0.05, 0.322, 0.13, 0.33))], -0.15)
    kit.painted(p, STEEL_DARK, road.rect(-0.17, 0.08, 0.17, 0.2), [], road.face_front(0.0645), road.FRONT, depth=(0, 0.003, 0))
    _warmer(p, -0.075, 0.05)
    _warmer(p, -0.04, 0.36)
    _basket(p)
    for role, y, z, handle in (("Pot_1", -0.075, 0.0544, "shoe_black"), ("Pot_2", -0.04, 0.3644, "food_orange")):
        with p.part(role, pivot=(0, y, z), kind="slide", axis="y", limit=-0.2):
            coffee_pot(p, (0.0, y), z, handle)
    p.trait("power")
    return p


def coffee_pot_alone():
    """A glass carafe half full of coffee, black handle and collar.

    Paint sections: clear_glass -> Pot neck; clear_brown -> Pot bowl; dark_brown -> Coffee; black -> Handle
    """
    p = kit.prop("RS_CoffeePot_01")
    coffee_pot(p, (-0.015, 0.0), 0.0, BLACK)
    return p


def _urn_tap(p, x):
    """A tap with a black lever at the foot of one tank."""
    rod(p, CHROME, (x, -0.135, 0.215), (x, -0.185, 0.215), 0.015, n=8)
    rod(p, CHROME, (x, -0.182, 0.222), (x, -0.182, 0.175), 0.009, n=6)
    rod(p, CHROME, (x, -0.175, 0.222), (x, -0.175, 0.25), 0.006, n=5)
    road.pill(p, BLACK, (x, -0.175, 0.246), (x, -0.205, 0.285), 0.012, n=6)


def _sight_glass(p, x):
    turn(p, [BROWN_GLASS, GLASS], [(0.3, 0.014), (0.52, 0.014), (0.63, 0.014)], (x, -0.152), n=10)
    turn(p, COFFEE, [(0.3, 0.009), (0.5195, 0.009)], (x, -0.152), n=8)
    for z in (0.3, 0.63):
        turn(p, STEEL_DARK, [(z - 0.012, 0.018), (z + 0.012, 0.018)], (x, -0.152), n=8)
        rod(p, STEEL_DARK, (x, -0.152, z), (x, -0.115, z), 0.008, n=5)


def _urn_lid(p, x, role):
    """A domed lid resting on the tank's rim, its leaf joined to a knuckle on a hinge line at the back of the rim."""
    pivot = (x, 0.162, 0.766)
    with p.part(role, pivot=pivot, axis="x", limit=-95.0):
        turn(p, CHROME, [(0.7597, 0.15), (0.772, 0.149), (0.798, 0.1), (0.812, 0.035)], (x, 0.0), n=16)
        turn(p, BLACK, [(0.81, 0.014), (0.825, 0.026), (0.842, 0.022), (0.852, 0.008)], (x, 0.0), n=10)
        box(p, CHROME, (x - 0.027, 0.125, 0.762), (x + 0.027, 0.163, 0.7715), r=0.002, bev=0.001)
        rod(p, STEEL_DARK, (x - 0.028, 0.162, 0.766), (x + 0.028, 0.162, 0.766), 0.0095, n=8)
    for side in (-0.04, 0.04):
        rod(p, STEEL_DARK, (x + side - 0.0117, 0.162, 0.766), (x + side + 0.0117, 0.162, 0.766), 0.009, n=8)
        box(p, STEEL_DARK, (x + side - 0.0105, 0.133, 0.73), (x + side + 0.0105, 0.164, 0.7585), r=0.002, bev=0.001)


def coffee_urn():
    """A twin urn: a base cabinet with a drip tray, two hollow tanks with coffee in them, taps, sight glasses and Lid_1, Lid_2.

    Paint sections: metal_galv -> Tanks and lids; office_dark -> Base; metal_dark -> Bands and fittings; black -> Faucets and knobs;
    clear_glass -> Sight glass tops; clear_brown -> Sight glass levels; dark_brown -> Coffee; label_red -> Base stripe
    """
    p = kit.prop("RS_CoffeeUrn_01")
    road.rounded_slab(p, "office_dark", kit.rrect(-0.375, 0.375, -0.21, 0.2, 0.05, seg=2), "z", 0.0, 0.13, 0.02)
    on_front(p, RED, road.rect(-0.3, 0.05, 0.3, 0.075), [], -0.21)
    box(p, STEEL_DARK, (-0.3, -0.21, 0.13 - SINK), (0.3, -0.145, 0.142), r=0.012)
    for i, x in enumerate((-0.19, 0.19), 1):
        turn(p, CHROME, [(0.129, 0.138), (0.14, 0.145), (0.75, 0.145), (0.76, 0.15), (0.76, 0.136), (0.16, 0.134)], (x, 0.0), n=16)
        for z in (0.17, 0.705):
            turn(p, STEEL_DARK, [(z, 0.1445), (z, 0.149), (z + 0.022, 0.149), (z + 0.022, 0.1445)], (x, 0.0), n=16, loop=True)
        turn(p, COFFEE, [(0.16 - SINK, 0.1343), (0.55, 0.1343)], (x, 0.0), n=16)
        _urn_tap(p, x)
        _sight_glass(p, x + (0.07 if x < 0 else -0.07))
        _urn_lid(p, x, f"Lid_{i}")
    p.trait("power")
    return p


def _group(p, x, number):
    """A group head under the overhang with its portafilter, and Lever_n on a pin between two ears over it."""
    turn(p, CHROME, [(0.305, 0.04), (0.315, 0.048), (0.3405, 0.048)], (x, -0.12), n=12)
    turn(p, STEEL_DARK, [(0.272, 0.028), (0.29, 0.038), (0.3053, 0.038)], (x, -0.12), n=12)
    lib.sweep(p, BLACK, [(x, -0.152, 0.29), (x, -0.215, 0.282), (x, -0.245, 0.266)], [0.009, 0.014, 0.015], n=8)
    for dx in (-0.012, 0.012):
        rod(p, STEEL_DARK, (x + dx, -0.12, 0.274), (x + dx, -0.12, 0.25), 0.006, n=5)
    pivot = (x, -0.19, 0.44)
    with p.part(f"Lever_{number}", pivot=pivot, axis="x", limit=45.0):
        rod(p, STEEL_DARK, (x - 0.0156, -0.19, 0.44), (x + 0.0156, -0.19, 0.44), 0.0095, n=8)
        rod(p, CHROME, pivot, (x, -0.252, 0.537), 0.01, n=6)
        ball(p, BLACK, (x, -0.254, 0.54), 0.022)
    for s in (-1, 1):
        rod(p, STEEL_DARK, (x + s * 0.0155, -0.19, 0.44), (x + s * 0.027, -0.19, 0.44), 0.011, n=8)
        box(p, STEEL_DARK, (x + s * 0.0212 - 0.0055, -0.19, 0.432), (x + s * 0.0212 + 0.0055, -0.1797, 0.448), r=0.001, bev=0.0006)


def espresso():
    """A lever espresso machine: a chrome case with enamel cheeks, a drip tray with a grid, two group heads with portafilters,
    hinged Lever_1 and Lever_2, two steam wands, a gauge, and a railed top with cups.

    Paint sections: metal_galv -> Case; label_red -> Side cheeks; office_dark -> Drip tray; rubber -> Drip grid; metal_dark ->
    Fittings; black -> Handles and knobs; paint_white -> Gauge face; porcelain -> Cups; cloth_red -> Cup stripes
    """
    p = kit.prop("RS_EspressoMachine_01")
    side = [(-0.21, 0.0), (0.24, 0.0), (0.24, 0.47), (0.2, 0.52), (-0.13, 0.52), (-0.18, 0.48), (-0.18, 0.34), (-0.04, 0.34),
            (-0.04, 0.09), (-0.21, 0.09)]
    kit.skin(p, [kit.ring("x", x, side) for x in (-0.35, 0.35)], [CHROME, CHROME, CHROME])
    for x0, x1 in ((-0.375, -0.3495), (0.3495, 0.375)):
        kit.skin(p, [kit.ring("x", x, [(y, max(z, 0.0)) for y, z in kit.inset(side, -0.004)]) for x in (x0, x1)], [RED, RED, RED])
    kit.frame(p, "office_dark", road.rect(-0.33, -0.205, 0.33, -0.045), road.rect(-0.31, -0.19, 0.31, -0.06), "z", 0.104,
              0.09 - SINK, bev=0.003)
    for i in range(13):
        x = -0.3 + 0.05 * i
        box(p, "rubber", (x - 0.008, -0.193, 0.094), (x + 0.008, -0.057, 0.101), r=0.001, bev=0.001)
    for number, x in enumerate((-0.14, 0.14), 1):
        _group(p, x, number)
    for s in (-1, 1):
        lib.sweep(p, CHROME, [(s * 0.3, -0.09, 0.345), (s * 0.3, -0.13, 0.31), (s * 0.315, -0.16, 0.18), (s * 0.315, -0.165, 0.14)],
                  [0.008, 0.008, 0.007, 0.007], n=6)
        rod(p, BLACK, (s * 0.315, -0.165, 0.145), (s * 0.315, -0.167, 0.125), 0.011, n=6)
    marks = [(WHITE, road.circle(0.0, 0.413, 0.038, 12)), (RED, [(-0.003, 0.41), (0.022, 0.432), (0.004, 0.408)]),
             (BLACK, road.circle(0.0, 0.41, 0.006, 6))]
    on_front(p, STEEL_DARK, road.circle(0.0, 0.413, 0.048, 14), marks, -0.18)
    for y in (-0.11, 0.19):
        rod(p, CHROME, (-0.32, y, 0.56), (0.32, y, 0.56), 0.007, n=5)
        for x in (-0.32, 0.32):
            rod(p, CHROME, (x, y, 0.515), (x, y, 0.563), 0.008, n=5)
    for x in (-0.32, 0.32):
        rod(p, CHROME, (x, -0.11, 0.56), (x, 0.19, 0.56), 0.007, n=5)
    for i in range(6):
        x, y = -0.21 + 0.21 * (i % 3), -0.04 + 0.13 * (i // 3)
        cup(p, (x, y), 0.52 - SINK, 0.034, 0.055, stripe="cloth_red", handle=1, n=8, fill=False)
    p.trait("power", "noisy")
    return p


# ===== Soda fountains ===============================================================================================
def _lever(p, number, x):
    """A paddle lever hanging in front of its nozzle from two ears under the head."""
    pivot = (x, -0.1, 0.511)
    with p.part(f"Lever_{number}", pivot=pivot, axis="x", limit=14.0):
        rod(p, BLACK, (x - 0.0188, -0.1, 0.511), (x + 0.0188, -0.1, 0.511), 0.007, n=5)
        box(p, BLACK, (x - 0.014, -0.105, 0.42), (x + 0.014, -0.096, 0.511), r=0.004, axis="y")
    for s in (-1, 1):
        rod(p, CHROME, (x + s * 0.0185, -0.1, 0.511), (x + s * 0.028, -0.1, 0.511), 0.008, n=5)
        box(p, CHROME, (x + s * 0.0232 - 0.0046, -0.108, 0.511), (x + s * 0.0232 + 0.0046, -0.092, 0.5205), r=0.001, bev=0.0006)


def _ice_bin(p):
    """The ice bin on top: open box, cubes on its floor, Lid hinged at the back."""
    kit.frame(p, CHROME, kit.rrect(-0.34, 0.34, 0.0, 0.3, 0.02, seg=1), kit.rrect(-0.32, 0.32, 0.02, 0.28, 0.01, seg=1), "z",
              0.8, 0.74 - SINK, bev=0.004)
    for k in range(8):
        x = -0.24 + 0.16 * (k % 4) + 0.012 * (k % 3)
        y = 0.09 + 0.11 * (k // 4)
        box(p, "porcelain", (x - 0.028, y - 0.028, 0.74 - SINK), (x + 0.028, y + 0.028, 0.772 + 0.006 * (k % 3)), r=0.008)
    pivot = (0.0, 0.306, 0.808)
    with p.part("Lid", pivot=pivot, axis="x", limit=-95.0):
        box(p, "office_grey", (-0.34, 0.0, 0.7999), (0.34, 0.3, 0.815), r=0.012)
        road.pill(p, BLACK, (-0.07, 0.02, 0.821), (0.07, 0.02, 0.821), 0.009)
        rod(p, STEEL_DARK, (-0.1, 0.306, 0.808), (0.1, 0.306, 0.808), 0.008, n=8)
    for x in (-0.115, 0.115):
        rod(p, STEEL_DARK, (x - 0.011, 0.306, 0.808), (x + 0.011, 0.306, 0.808), 0.008, n=8)
        box(p, STEEL_DARK, (x - 0.01, 0.296, 0.785), (x + 0.01, 0.31, 0.806), r=0.002)


def soda_six():
    """A six-head dispenser: cabinet with a ledge and drip tray grid, flavor head with color tags, six nozzles, Lever_1..6, and an ice
    bin with its Lid on top.

    Paint sections: metal_galv -> Cabinet; office_dark -> Head panel; black -> Levers and nozzles; label_red, food_orange,
    paint_yellow, plant_green, label_blue, fabric_pink -> Flavor tags; paint_white -> Tag dots; metal_dark -> Drip tray;
    fur_grey -> Grate; office_grey -> Ice lid; porcelain -> Ice
    """
    p = kit.prop("RS_SodaFountain_01")
    side = [(-0.32, 0.0), (0.32, 0.0), (0.32, 0.74), (-0.08, 0.74), (-0.12, 0.69), (-0.12, 0.52), (-0.04, 0.52), (-0.04, 0.09),
            (-0.32, 0.09)]
    kit.skin(p, [kit.ring("x", x, side) for x in (-0.375, 0.375)], [CHROME, "office_dark", "office_dark"])
    flavors = (RED, "food_orange", "paint_yellow", "plant_green", "label_blue", "fabric_pink")
    xs = [-0.2875 + 0.115 * i for i in range(6)]
    marks = [(c, road.rect(x - 0.038, 0.575, x + 0.038, 0.665)) for c, x in zip(flavors, xs)]
    marks += [(WHITE, road.circle(x, 0.62, 0.02, 8)) for x in xs]
    on_front(p, "office_dark", road.rect(-0.355, 0.54, 0.355, 0.685), marks, -0.12)
    kit.frame(p, STEEL_DARK, road.rect(-0.34, -0.31, 0.34, -0.055), road.rect(-0.32, -0.295, 0.32, -0.07), "z", 0.108,
              0.09 - SINK, bev=0.003)
    for i in range(9):
        x = -0.28 + 0.07 * i
        box(p, "fur_grey", (x - 0.011, -0.298, 0.096), (x + 0.011, -0.067, 0.104), r=0.001, bev=0.001)
    for i, x in enumerate(xs, 1):
        turn(p, BLACK, [(0.462, 0.012), (0.49, 0.02), (0.5205, 0.02)], (x, -0.064), n=6)
        _lever(p, i, x)
    _ice_bin(p)
    p.trait("power")
    return p


def _arm(p, number, x, knob):
    """A 1950s draft arm: a chrome column with a collar, a spout bending forward, and a tall handle (Lever_n) on a pin between two
    ears on top of the column."""
    turn(p, CHROME, [(0.1597, 0.04), (0.172, 0.038), (0.185, 0.022), (0.3, 0.018), (0.315, 0.03), (0.355, 0.03), (0.37, 0.012)],
         (x, 0.06), n=12)
    lib.sweep(p, CHROME, [(x, 0.05, 0.335), (x, -0.02, 0.36), (x, -0.07, 0.34), (x, -0.08, 0.29)], [0.012, 0.012, 0.011, 0.009],
              n=8)
    pivot = (x, 0.06, 0.382)
    with p.part(f"Lever_{number}", pivot=pivot, axis="x", limit=30.0):
        rod(p, STEEL_DARK, (x - 0.0081, 0.06, 0.382), (x + 0.0081, 0.06, 0.382), 0.0065, n=8)
        rod(p, STEEL_DARK, pivot, (x, 0.06, 0.42), 0.007, n=6)
        turn(p, knob, [(0.41, 0.012), (0.43, 0.019), (0.515, 0.026), (0.545, 0.02), (0.552, 0.008)], (x, 0.06), n=10)
    for s in (-1, 1):
        box(p, CHROME, (x + s * 0.012 - 0.004, 0.052, 0.3665), (x + s * 0.012 + 0.004, 0.068, 0.39), r=0.001, bev=0.0006)


def soda_draft():
    """Three draft arms on a marble block with a drip grate in front of them.

    Paint sections: porcelain -> Marble; hair_grey -> Veins; metal_galv -> Arms; metal_dark -> Handle stems; office_dark -> Drip
    tray; fur_grey -> Grate; label_red -> Left handle; paint_white -> Middle handle; label_blue -> Right handle; office_grey ->
    Plinth
    """
    p = kit.prop("RS_SodaFountain_02")
    box(p, "office_grey", (-0.25, -0.2, 0.0), (0.25, 0.2, 0.025), r=0.02, bev=0.004)
    box(p, "porcelain", (-0.235, -0.185, 0.0247), (0.235, 0.185, 0.16), r=0.018, bev=0.006)
    veins = [("hair_grey", [(-0.2, 0.05), (-0.19, 0.045), (-0.09, 0.11), (-0.02, 0.1), (0.03, 0.14), (-0.02, 0.108),
                            (-0.092, 0.118)]),
             ("hair_grey", [(0.05, 0.04), (0.12, 0.075), (0.2, 0.065), (0.201, 0.072), (0.117, 0.083)])]
    on_front(p, "porcelain", road.rect(-0.215, 0.035, 0.215, 0.148), veins, -0.185)
    for number, (x, knob) in enumerate(((-0.14, RED), (0.0, WHITE), (0.14, "label_blue")), 1):
        _arm(p, number, x, knob)
    kit.frame(p, "office_dark", road.rect(-0.2, -0.165, 0.2, -0.035), road.rect(-0.188, -0.153, 0.188, -0.047), "z", 0.174,
              0.16 - SINK, bev=0.002)
    for i in range(10):
        x = -0.166 + 0.037 * i
        box(p, "fur_grey", (x - 0.007, -0.156, 0.163), (x + 0.007, -0.044, 0.17), r=0.001, bev=0.001)
    return p


# ===== Ice cream ====================================================================================================
TUBS = (("meat_red", -0.4, -0.14), ("dough", 0.0, -0.14), ("brown_coat", 0.4, -0.14), ("tile_green", -0.4, 0.14),
        ("food_orange", 0.0, 0.14), ("denim", 0.4, 0.14))
SCOOPS = ((0.045, -0.035, 0.05, 0.045), (-0.045, 0.045, 0.045, 0.028))      # (dx, dy, reach, depth) of each hollow


def _dent(u, v):
    """How deep the scoops have gone at (u, v) from a tub's middle."""
    deep = 0.0
    for dx, dy, reach, depth in SCOOPS:
        near = 1 - ((u - dx) ** 2 + (v - dy) ** 2) / reach ** 2
        deep = max(deep, depth * max(0.0, near) ** 0.5)
    return deep


def _tub(p, colour, x, y):
    """A tub hanging in its hole, part full, its ice cream hollowed where scoops were taken."""
    turn(p, PAPER, [(0.6, 0.125), (0.898, 0.141), (0.898, 0.133), (0.612, 0.118)], (x, y), n=16)
    n = 14

    def ring(r, height, dented):
        pts = [(r * cos(2 * pi * k / n), r * sin(2 * pi * k / n)) for k in range(n)]
        return [kit.Vector((x + u, y + v, height - (_dent(u, v) if dented else 0.0))) for u, v in pts]

    rings = [ring(0.118, 0.612 - SINK, False), ring(0.133, 0.874, False), ring(0.124, 0.892, True)]
    rings += [ring(r, 0.897, True) for r in (0.09, 0.05, 0.012)]
    kit.skin(p, rings, colour)


def _freezer_lid(p, number, x0, x1):
    """A framed clear lid lifted by its handle on the server's side (+Y) and hinged on the side of the sneeze guard, so it opens
    away from the person scooping."""
    pivot = ((x0 + x1) / 2, -0.298, 0.912)
    with p.part(f"Lid_{number}", pivot=pivot, axis="x", limit=80.0):
        kit.frame(p, CHROME, road.rect(x0, -0.29, x1, 0.298), road.rect(x0 + 0.028, -0.262, x1 - 0.028, 0.27), "z", 0.915,
                  0.9007, bev=0.003)
        glass(p, "z", 0.908, road.rect(x0 + 0.026, -0.264, x1 - 0.026, 0.272))
        road.pill(p, BLACK, (pivot[0] - 0.07, 0.284, 0.922), (pivot[0] + 0.07, 0.284, 0.922), 0.01)
        rod(p, STEEL_DARK, (pivot[0] - 0.14, -0.298, 0.912), (pivot[0] + 0.14, -0.298, 0.912), 0.01, n=8)
    for dx in (-0.156, 0.156):
        rod(p, STEEL_DARK, (pivot[0] + dx - 0.0115, -0.298, 0.912), (pivot[0] + dx + 0.0115, -0.298, 0.912), 0.01, n=8)
        box(p, STEEL_DARK, (pivot[0] + dx - 0.01, -0.31, 0.898), (pivot[0] + dx + 0.01, -0.29, 0.91), r=0.002)


def ice_cream_freezer():
    """A dipping cabinet: an insulated hollow case, a deck with six holes, six tubs, Lid_1 and Lid_2 over them and a glass sneeze
    guard on two posts at the front.

    Paint sections: enamel_white -> Cabinet; office_dark -> Kickplate; fabric_pink -> Front stripe; trailer_teal -> Thin stripe;
    metal_galv -> Deck and lids; paper -> Tubs; meat_red, dough, brown_coat, tile_green, food_orange, denim -> Flavors;
    clear_glass -> Guard and lid glass; office_grey -> Guard posts; black -> Lid handles; metal_dark -> Lid hinges
    """
    p = kit.prop("RS_IceCreamFreezer_01")
    outer = kit.rrect(-0.625, 0.625, -0.33, 0.34, 0.06, seg=3)
    hole = kit.rrect(-0.575, 0.575, -0.29, 0.3, 0.02, seg=3)
    kit.skin(p, [kit.ring("z", 0.0, kit.inset(outer, 0.03)), kit.ring("z", 0.09, kit.inset(outer, 0.03)), kit.ring("z", 0.09, outer),
                 kit.ring("z", 0.89, outer), kit.ring("z", 0.89, hole), kit.ring("z", 0.56, hole)],
             ["office_dark", "office_dark", "enamel_white", "enamel_white", "enamel_white", "office_dark", "enamel_white"])
    on_front(p, "fabric_pink", road.rect(-0.53, 0.42, 0.53, 0.62), [("trailer_teal", road.rect(-0.515, 0.45, 0.515, 0.48))], -0.33)
    deck = road.rect(-0.605, -0.315, 0.605, 0.325)
    holes = [(None, road.circle(x, y, 0.137, 18)) for _, x, y in TUBS]
    kit.painted(p, CHROME, deck, holes, lambda u, v: (u, v, 0.901), (0, 0, 1), depth=(0, 0, -0.012))
    for colour, x, y in TUBS:
        _tub(p, colour, x, y)
    _freezer_lid(p, 1, -0.598, -0.008)
    _freezer_lid(p, 2, 0.008, 0.598)
    for x in (-0.605, 0.605):
        road.post(p, "office_grey", x, -0.318, 0.9 - SINK, 1.2, 0.012, base=0.018, bolts=False)
    rod(p, "office_grey", (-0.605, -0.318, 1.19), (0.605, -0.318, 1.19), 0.012, n=8)
    glass(p, "y", -0.318, road.rect(-0.598, 0.96, 0.598, 1.185))
    p.trait("power")
    return p


# ===== Napkins ======================================================================================================
def _napkin_end(p, side):
    """One face of the tall dispenser: the spring plate with its slot and the napkin hanging out of it."""
    y = side * 0.05
    plate = road.rect(-0.0412, 0.0188, 0.0412, 0.1662)
    slot = (BLACK, road.rect(-0.026, 0.108, 0.026, 0.124))
    kit.painted(p, CHROME, plate, [slot], road.face_front(y), (0, side, 0), depth=(0, -side * 0.004, 0))
    sheet = [(y - side * 0.002, 0.117), (y + side * 0.014, 0.112), (y + side * 0.022, 0.09), (y + side * 0.026, 0.06)]
    rings = [kit.ring("x", x, sheet + [(a + side * 0.0016, b + 0.0012) for a, b in sheet[::-1]]) for x in (-0.023, 0.023)]
    kit.skin(p, rings, PAPER)


def napkins_tall():
    """The tall chrome dispenser: a shell open at both ends, a stack of napkins in it between two spring plates, each with a slot
    and a napkin hanging out.

    Paint sections: metal_galv -> Case and faces; paper, paint_white -> Napkins; black -> Slots; metal_dark -> Foot
    """
    p = kit.prop("RS_NapkinDispenser_01")
    outer = kit.rrect(-0.05, 0.05, 0.006, 0.19, 0.008, 0.028, seg=3)
    hole = kit.rrect(-0.041, 0.041, 0.019, 0.166, 0.003, 0.018, seg=3)
    kit.frame(p, CHROME, outer, hole, "y", -0.06, 0.06, bev=0.005)
    box(p, STEEL_DARK, (-0.052, -0.056, 0.0), (0.052, 0.056, 0.009), r=0.008)
    for i in range(6):
        box(p, PAPER if i % 2 else WHITE, (-0.036, -0.047, 0.019 - SINK + 0.019 * i), (0.036, 0.047, 0.038 + 0.019 * i), r=0.002,
            bev=0.0008)
    for side in (-1, 1):
        _napkin_end(p, side)
    return p


def napkins_flat():
    """The low flat holder: a chrome tray with side walls, napkins in it, a weighted bar on two uprights lying across them.

    Paint sections: metal_galv -> Tray and bar; paper -> Napkins; paint_white -> Top napkin; black -> Bar weight
    """
    p = kit.prop("RS_NapkinDispenser_02")
    box(p, CHROME, (-0.095, -0.095, 0.0), (0.095, 0.095, 0.012), r=0.012, bev=0.003)
    for x in (-0.09, 0.09):
        box(p, CHROME, (x - 0.004, -0.08, 0.0117), (x + 0.004, 0.08, 0.05), r=0.002, axis="x")
    for i in range(5):
        box(p, PAPER, (-0.078 + 0.001 * (i % 2), -0.078, 0.0117 + 0.007 * i), (0.078, 0.078 - 0.001 * (i % 3), 0.019 + 0.007 * i),
            r=0.003, bev=0.0008)
    sheet = [(-0.075, -0.075), (0.06, -0.078), (0.078, -0.052), (0.075, 0.07), (-0.07, 0.078)]
    kit.slab(p, WHITE, sheet, "z", 0.0467, 0.0505, bev=0.001)
    lib.sweep(p, CHROME, [(-0.092, 0, 0.045), (-0.09, 0, 0.078), (-0.04, 0, 0.056), (0.04, 0, 0.056), (0.09, 0, 0.078),
                          (0.092, 0, 0.045)], 0.0045, n=6)
    turn(p, BLACK, [(0.0502, 0.02), (0.062, 0.02), (0.07, 0.008)], n=12)
    return p


# ===== Registers and terminals ======================================================================================
def _till(p, colour, front_colour, half):
    """The drawer housing (z 0..0.12) and the Drawer in it: a till with bills and coins behind a front with a pull."""
    outline = kit.rrect(-half, half, 0.0, 0.12, 0.012, seg=2)
    hole = kit.rrect(-half + 0.02, half - 0.02, 0.016, 0.104, 0.004, seg=2)
    kit.shell(p, colour, STEEL_DARK, outline, hole, -0.18, 0.2, 0.17, bev=0.008)
    inner = half - 0.0235
    with p.part("Drawer", pivot=(0, -0.18, 0.06), kind="slide", axis="y", limit=-0.17):
        box(p, front_colour, (-half + 0.008, -0.1945, 0.01), (half - 0.008, -0.1799, 0.11), r=0.008, axis="y")
        box(p, STEEL_DARK, (-inner, -0.181, 0.0162), (inner, 0.15, 0.028), r=0.002)
        for x0, x1 in ((-inner, -inner + 0.008), (inner - 0.008, inner)):
            box(p, STEEL_DARK, (x0, -0.181, 0.027), (x1, 0.15, 0.07), r=0.001)
        box(p, STEEL_DARK, (-inner + 0.007, 0.142, 0.027), (inner - 0.007, 0.15, 0.07), r=0.001)
        box(p, STEEL_DARK, (-inner + 0.007, -0.055, 0.027), (inner - 0.007, -0.048, 0.06), r=0.001)
        width = (inner - 0.008) * 2 / 4
        for i in range(4):
            x = -inner + 0.008 + width * i
            if i:
                box(p, STEEL_DARK, (x - 0.003, -0.049, 0.027), (x + 0.003, 0.143, 0.058), r=0.001)
            on_top(p, "fabric_green", road.rect(x + 0.01, -0.035, x + width - 0.01, 0.125),
                   [("plant_green", road.circle(x + width / 2, 0.045, width * 0.2, 8))], 0.035 + 0.004 * i, thick=0.0085 + 0.004 * i)
            for k in range(3):
                turn(p, "gold" if i % 2 else "fur_grey", [(0, 0.014), (0.005 + 0.003 * k, 0.014)],
                     (x + width / 2 + 0.008 * (k - 1), -0.15 + 0.035 * k), n=8, z=0.028 - SINK)
        road.pill(p, CHROME, (-0.035, -0.202, 0.062), (0.035, -0.202, 0.062), 0.008)
        for x in (-0.028, 0.028):
            rod(p, CHROME, (x, -0.202, 0.062), (x, -0.192, 0.062), 0.005, n=5)


def _keys(p, start, end, columns, rows, colours):
    """Round keys on stems standing square off a sloping bank that runs from start to end, both (y, z)."""
    (y0, z0), (y1, z1) = start, end
    length = ((y1 - y0) ** 2 + (z1 - z0) ** 2) ** 0.5
    ny, nz = -(z1 - z0) / length, (y1 - y0) / length
    for row in range(rows):
        t = (row + 0.6) / (rows + 0.2)
        y, z = y0 + (y1 - y0) * t, z0 + (z1 - z0) * t
        for col in range(columns):
            x = -0.135 + 0.27 * col / (columns - 1)
            rod(p, colours[col % len(colours)], (x, y - ny * 0.003, z - nz * 0.003), (x, y + ny * 0.018, z + nz * 0.018), 0.013,
                n=6)


def _crank(p):
    """The crank on the right side, on a boss."""
    pivot = (0.19, 0.11, 0.28)
    rod(p, "siding_grey", (0.175, 0.11, 0.28), (0.1855, 0.11, 0.28), 0.028, n=10)
    with p.part("Crank", pivot=pivot, axis="x", limit=180.0):
        rod(p, "siding_grey", (0.1852, 0.11, 0.28), (0.204, 0.11, 0.28), 0.012, n=8)
        lib.sweep(p, "siding_grey", [(0.199, 0.11, 0.28), (0.202, 0.09, 0.25), (0.202, 0.07, 0.215)], 0.008, n=6)
        road.pill(p, "siding_grey", (0.198, 0.07, 0.215), (0.235, 0.07, 0.215), 0.013)


def register_old():
    """A 1950s register: drawer housing with Drawer (bills and coins), marble shelf, a brass body with rounded shoulders, four rows
    of round keys on a sloping bank, a glass window with the figures popped up in it, and a Crank.

    Paint sections: copper -> Body and drawer; porcelain -> Marble shelf; hair_grey -> Veins; metal_galv -> Trim; siding_grey ->
    Crank; paint_white -> Plain keys; black -> Dark keys; hair_black -> Figures; label_red -> Right keys; paper -> Figure cards;
    clear_glass -> Window; metal_dark -> Till; fabric_green, plant_green -> Bills; gold -> Gold coins; fur_grey -> Silver coins
    """
    p = kit.prop("RS_CashRegister_01")
    _till(p, BRASS, BRASS, 0.21)
    box(p, "porcelain", (-0.21, -0.195, 0.1197), (0.21, -0.1, 0.14), r=0.012, bev=0.004)
    on_top(p, "porcelain", road.rect(-0.19, -0.185, 0.19, -0.13),
           [("hair_grey", [(-0.15, -0.18), (-0.06, -0.16), (0.03, -0.165), (0.09, -0.14), (0.028, -0.158), (-0.062, -0.152)])], 0.14)
    side = [(-0.115, 0.1197), (0.2, 0.1197), (0.2, 0.42), (0.17, 0.46), (0.11, 0.475), (0.065, 0.46), (0.045, 0.41),
            (0.045, 0.31), (-0.115, 0.2)]
    road.rounded_slab(p, BRASS, side, "x", -0.18, 0.18, 0.022, steps=2)
    _keys(p, (-0.115, 0.2), (0.045, 0.31), 7, 4, (WHITE, WHITE, BLACK, BLACK, WHITE, WHITE, RED))
    kit.frame(p, CHROME, kit.rrect(-0.14, 0.14, 0.335, 0.445, 0.02, seg=2), kit.rrect(-0.12, 0.12, 0.352, 0.43, 0.008, seg=2),
              "y", 0.008, 0.05, bev=0.004)
    for i, text in enumerate(("4", ".", "7", "5")):
        x = -0.095 + (0.0, 0.052, 0.078, 0.14)[i]
        wide = 0.02 if text == "." else 0.05
        on_front(p, PAPER, road.rect(x, 0.3517, x + wide, 0.421),
                 road.bold_marks("hair_black", text, x + (0.006 if text == "." else 0.011), 0.362, 0.048), 0.031)
    glass(p, "y", 0.013, road.rect(-0.122, 0.35, 0.122, 0.432))
    on_front(p, BRASS, road.rect(-0.11, 0.132, 0.11, 0.185), [(CHROME, road.rect(-0.09, 0.152, 0.09, 0.166))], -0.115)
    _crank(p)
    return p


def register_new():
    """A 1980s electronic register: drawer housing and Drawer, a wedge body with square keys, a receipt slip, and a display on a
    pole.

    Paint sections: enamel_cream -> Body; office_grey -> Drawer front; metal_galv -> Drawer pull; siding_grey -> Printer;
    office_dark -> Keyboard; grey_suit -> Display pole; paint_white -> Number keys; fabric_blue -> Side keys; label_red -> Total
    key; screen -> Display; glow_green -> Figures; paper -> Receipt; metal_dark -> Till; fabric_green, plant_green -> Bills;
    gold -> Gold coins; fur_grey -> Silver coins; hair_grey -> Writing
    """
    p = kit.prop("RS_CashRegister_02")
    _till(p, "enamel_cream", "office_grey", 0.21)
    side = [(-0.17, 0.1197), (0.2, 0.1197), (0.2, 0.245), (0.06, 0.245), (-0.17, 0.165)]
    road.rounded_slab(p, "enamel_cream", side, "x", -0.19, 0.19, 0.008, steps=1)
    slope = 0.08 / 0.23

    def bank(y, lift):
        return 0.165 + (y + 0.17) * slope + lift

    pad = [(-0.155, bank(-0.155, -0.002)), (0.04, bank(0.04, -0.002)), (0.04, bank(0.04, 0.004)), (-0.155, bank(-0.155, 0.004))]
    kit.skin(p, [kit.ring("x", x, pad) for x in (-0.16, 0.16)], "office_dark")
    for row in range(4):
        y = -0.14 + 0.047 * row
        for col in range(6):
            x = -0.13 + 0.048 * col + (0.012 if col > 2 else 0)
            colour = "fabric_blue" if col > 3 else WHITE
            if (col, row) == (5, 0):
                colour = RED
            key = [(y, bank(y, 0.002)), (y + 0.034, bank(y + 0.034, 0.002)), (y + 0.032, bank(y + 0.032, 0.017)),
                   (y + 0.004, bank(y + 0.004, 0.017))]
            kit.skin(p, [kit.ring("x", at, key) for at in (x - 0.017, x + 0.017)], colour)
    box(p, "siding_grey", (0.06, 0.09, 0.2447), (0.17, 0.18, 0.265), r=0.01)
    on_top(p, PAPER, road.rect(0.08, 0.11, 0.15, 0.16), [("hair_grey", road.rect(0.09, 0.125, 0.14, 0.13))], 0.266, thick=0.002)
    turn(p, "grey_suit", [(0.2447, 0.035), (0.255, 0.03), (0.262, 0.012), (0.34, 0.012)], (-0.08, 0.12), n=10)
    box(p, "grey_suit", (-0.17, 0.09, 0.335), (0.01, 0.15, 0.42), r=0.012, axis="y")
    on_front(p, "screen", road.rect(-0.155, 0.347, -0.005, 0.408), road.bold_marks("glow_green", "12.50", -0.135, 0.36, 0.036), 0.09)
    p.trait("power")
    return p


def card_terminal():
    """A tilted screen on a stand, and beside it a card reader with keypad, slot and card, joined to the stand by a coiled lead.

    Paint sections: office_dark -> Stand and frame; metal_galv -> Neck; screen -> Screen; glow_cyan -> Screen text; label_blue
    -> Screen button; fabric_blue -> Payment card; black -> Reader; paint_white -> Keys; label_red, plant_green -> Cancel and
    enter keys; paint_yellow -> Clear key; fabric_grey -> Lead
    """
    p = kit.prop("RS_CardTerminal_01")
    turn(p, "office_dark", [(0, 0.075), (0.012, 0.072), (0.022, 0.03), (0.028, 0.02)], (-0.06, 0.03), n=16)
    rod(p, CHROME, (-0.06, 0.03, 0.022), (-0.06, 0.045, 0.27), 0.014, n=8)
    lean = 0.22

    def face_y(z, ahead):
        return 0.01 + (z - 0.28) * lean - ahead

    side = [(face_y(0.19, 0), 0.19), (face_y(0.19, -0.028), 0.19), (face_y(0.37, -0.028), 0.37), (face_y(0.37, 0), 0.37)]
    road.rounded_slab(p, "office_dark", side, "x", -0.17, 0.05, 0.006, steps=1)
    marks = [("glow_cyan", road.rect(-0.14, 0.325, -0.03, 0.337)), ("glow_cyan", road.rect(-0.14, 0.296, -0.06, 0.305)),
             ("glow_cyan", road.rect(-0.14, 0.272, -0.07, 0.281)), ("label_blue", road.rect(-0.05, 0.22, 0.025, 0.252))]
    kit.painted(p, "screen", road.rect(-0.155, 0.205, 0.035, 0.355), marks, lambda u, v: (u, face_y(v, 0.0008), v), road.FRONT,
                depth=(0, 0.003, 0))
    reader = [(-0.13, 0.0), (0.03, 0.0), (0.03, 0.065), (-0.13, 0.028)]
    road.rounded_slab(p, BLACK, reader, "x", 0.07, 0.17, 0.008, steps=1)
    slope = 0.037 / 0.16
    for row in range(4):
        for col in range(3):
            x, y = 0.094 + 0.026 * col, -0.112 + 0.027 * row
            colour = WHITE if row else (RED, "paint_yellow", "plant_green")[col]
            key = [(y, 0.026 + (y + 0.13) * slope), (y + 0.018, 0.026 + (y + 0.018 + 0.13) * slope),
                   (y + 0.018, 0.034 + (y + 0.018 + 0.13) * slope), (y, 0.034 + (y + 0.13) * slope)]
            kit.skin(p, [kit.ring("x", at, key) for at in (x - 0.009, x + 0.009)], colour)
    box(p, "fabric_blue", (0.092, 0.0, 0.052), (0.148, 0.024, 0.11), r=0.008, axis="y")
    box(p, BLACK, (0.085, -0.004, 0.055), (0.155, 0.028, 0.068), r=0.004)
    road.coil(p, "fabric_grey", (0.075, 0.01, 0.018), (0.002, 0.03, 0.01), 0.008, 0.0028, turns=7)
    p.trait("power", "jam")
    return p


# ===== Jukebox, bell ================================================================================================
PAGE_ROD = 0.022                                       # the y of the rod the title leaf turns round
TABS = (RED, "label_blue", "plant_green", "paint_yellow")


def _page(p, colour, x0, x1, y, z0, side):
    """A card of titles from x0 to x1 facing `side` (-1 the front): four rows of a colored tab and a gray line."""
    marks = []
    for i, tab in enumerate(TABS):
        v = z0 + 0.014 + 0.024 * i
        inner, outer = (x0 + 0.008, x0 + 0.026) if side < 0 else (x1 - 0.026, x1 - 0.008)
        line = (x0 + 0.032, x1 - 0.008) if side < 0 else (x0 + 0.008, x1 - 0.032)
        marks.extend([(tab, road.rect(inner, v, outer, v + 0.013)),
                      ("hair_grey", road.rect(line[0], v + 0.002, line[1], v + 0.006)),
                      ("hair_grey", road.rect(line[0], v + 0.009, line[1] - 0.012, v + 0.012))])
    kit.painted(p, colour, road.rect(x0, z0, x1, 0.236), marks, road.face_front(y), (0, side, 0), depth=(0, -side * 0.0013, 0))


def _pages(p):
    """The open book of titles: a left and a right card standing on the floor of the window, and in front of the right one the
    leaf Pages, printed on both faces, that turns over to the left round an upright rod."""
    for x0, x1 in ((-0.097, -0.004), (0.004, 0.097)):
        _page(p, "enamel_cream", x0, x1, PAGE_ROD + 0.012, 0.12 - SINK, -1)
    with p.part("Pages", pivot=(0, PAGE_ROD, 0.186), axis="z", limit=-180.0):
        rod(p, CHROME, (0, PAGE_ROD, 0.119), (0, PAGE_ROD, 0.253), 0.0045, n=8)
        _page(p, PAPER, 0.003, 0.097, PAGE_ROD - 0.0012, 0.124, -1)
        _page(p, PAPER, 0.003, 0.097, PAGE_ROD + 0.0012, 0.124, 1)


def _cheek(p, side):
    """A thin colored cheek lying on the case's side and following its round shoulder."""
    turns = [pi / 8 * i for i in range(4)]
    outer = [(0.1445, 0.02)] + [(0.07 + 0.0745 * cos(a), 0.215 + 0.0745 * sin(a)) for a in turns]
    inner = [(0.07 + 0.069 * cos(a), 0.215 + 0.069 * sin(a)) for a in turns[::-1]] + [(0.139, 0.02)]
    outline = [(side * x, z) for x, z in outer + inner]
    kit.skin(p, [kit.ring("y", at, outline) for at in (-0.062, 0.062)], "cloth_red")


def table_jukebox():
    """A tabletop selector: a chrome case with a round top, a glazed window over an open book of titles whose leaf Pages turns,
    two rows of buttons, a coin slot, a thin cheek on each side and three fins on top.

    Paint sections: metal_galv -> Case; cloth_red -> Fins and sides; office_dark -> Inside; grey_suit -> Button panel; paper ->
    Turning leaf; enamel_cream -> Back pages; label_red, label_blue, plant_green, paint_yellow -> Title tabs; paint_white ->
    Lower buttons; cap_red -> Upper buttons; hair_grey -> Title lines; black -> Coin slot; clear_glass -> Window
    """
    p = kit.prop("RS_TableJukebox_01")
    outline = kit.rrect(-0.14, 0.14, 0.0, 0.285, 0.015, 0.07, seg=4)
    hole = kit.rrect(-0.11, 0.11, 0.12, 0.252, 0.008, 0.035, seg=4)
    kit.shell(p, CHROME, "office_dark", outline, hole, -0.085, 0.085, 0.055, bev=0.012)
    glass(p, "y", -0.08, kit.rrect(-0.112, 0.112, 0.118, 0.254, 0.008, 0.035, seg=4))
    _pages(p)
    on_front(p, "grey_suit", road.rect(-0.115, 0.02, 0.115, 0.105),
             [(CHROME, road.rect(0.058, 0.035, 0.1, 0.092)), (BLACK, road.rect(0.075, 0.045, 0.083, 0.082))], -0.085)
    for row, z in enumerate((0.045, 0.08)):
        for col in range(6):
            x = -0.095 + 0.027 * col
            rod(p, "cap_red" if row else WHITE, (x, -0.084, z), (x, -0.098, z), 0.009, n=6)
    for side in (-1, 1):
        _cheek(p, side)
    for x, high in ((-0.045, 0.3), (0.0, 0.32), (0.045, 0.3)):
        fin = [(-0.07, 0.276), (0.075, 0.276), (0.075, high), (0.03, high), (-0.05, 0.294)]
        kit.skin(p, [kit.ring("x", at, fin) for at in (x - 0.006, x + 0.006)], "cloth_red")
    p.trait("power", "noisy")
    return p


def service_bell():
    """A counter bell: black foot, hollow chrome dome with a hole in the crown, and the Plunger in it.

    Paint sections: black -> Foot; metal_galv -> Dome; metal_dark -> Plunger
    """
    p = kit.prop("RS_ServiceBell_01")
    turn(p, BLACK, [(0, 0.045), (0.009, 0.045), (0.013, 0.043)], n=20)
    turn(p, CHROME, [(0.0127, 0.042), (0.022, 0.041), (0.038, 0.03), (0.047, 0.016), (0.049, 0.0046), (0.045, 0.0046),
                     (0.035, 0.027), (0.02, 0.038), (0.0127, 0.039)], n=20, loop=True)
    with p.part("Plunger", pivot=(0, 0, 0.049), kind="slide", axis="z", limit=-0.007):
        turn(p, STEEL_DARK, [(0.036, 0.0048), (0.06, 0.0048)], n=20)
        turn(p, STEEL_DARK, [(0.0585, 0.008), (0.061, 0.012), (0.066, 0.008)], n=12)
    p.trait("noisy")
    return p


MODELS = {
    "RS_CoffeeBrewer_01": brewer, "RS_CoffeeUrn_01": coffee_urn, "RS_EspressoMachine_01": espresso,
    "RS_MilkshakeMixer_01": mixer_triple, "RS_MilkshakeMixer_02": mixer_single, "RS_SodaFountain_01": soda_six,
    "RS_SodaFountain_02": soda_draft, "RS_IceCreamFreezer_01": ice_cream_freezer, "RS_NapkinDispenser_01": napkins_tall,
    "RS_NapkinDispenser_02": napkins_flat, "RS_CashRegister_01": register_old, "RS_CashRegister_02": register_new,
    "RS_CardTerminal_01": card_terminal, "RS_TableJukebox_01": table_jukebox, "RS_ServiceBell_01": service_bell,
    "RS_CoffeePot_01": coffee_pot_alone,
}

if __name__ == "__main__":
    lib.run(MODELS, "Roadside")
