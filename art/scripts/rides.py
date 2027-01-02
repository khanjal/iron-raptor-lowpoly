"""What people on a street ride or push: a city bike, an electric stand-up scooter, a mobility scooter, a wheelchair, a rolling walker and a
stroller, and a dog's leash (docs/assets/briefs/rides.md, which has the sizes and the parts).

Run through tools/build_site_assets.py, group "rides". The front faces -Y, the origin is on the ground in the middle, so the model's own left
is +X. Wheels turn; what steers is one part (`Steering`) about the real, slanted axis with its wheel riding on it; small front wheels swivel
(`Caster_L`, `Caster_R`). Slots say where a rider's hips (Seat_1), hands and feet go. The versions for far off are in rides_far.py.
"""

import sys
from math import cos, pi, radians, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_inlay as inlay
import fresh_lib as lib
import props_lib
from fresh_lib import Prop, block, chamfered, lathe, prism, rod, skin, sweep
from mathutils import Vector

TYRE, STEEL, DARK, BLACK, GREY = "rubber", "metal_galv", "metal_dark", "black", "fabric_grey"
LAMP, REAR = "glow_warm", "glow_red"
TEAL, ORANGE, RED, BLUE, GREEN, NAVY = "trailer_teal", "basket_orange", "cloth_red", "truck_blue", "tractor_green", "navy"
WICKER, LEATHER = "tan", "leather_brown"
SIDES = (1, -1)                       # the model's left first
HIP = 0.08                            # m from a cushion to the hips of who sits on it
GRIP = (0.10, 0.10, 0.10)
FOOT = (0.11, 0.28, 0.10)

PIECES, piece = lib.registry()


def letter(side):
    return "L" if side > 0 else "R"


def mirrored(points):
    """The points of a bar's left half, from its end to the middle, with the right half behind them."""
    return list(points) + [(-x, y, z) for x, y, z in reversed(points) if abs(x) > 1e-6]


# ===== Wheels =======================================================================================================
def circle_at(x, centre, radius, n):
    """A ring of n corners round an axle; the corners reach out so that a flat side at the bottom is on the ground."""
    y, z = centre
    reach = radius / cos(pi / n)
    return [(x, y + reach * cos(2 * pi * (k + 0.5) / n - pi / 2), z + reach * sin(2 * pi * (k + 0.5) / n - pi / 2)) for k in range(n)]


def solid_wheel(p, at, radius, width, hub=STEEL, n=14):
    """A small wheel with a hub in each face, as casters and scooters have."""
    x, y, z = at
    rings = [circle_at(x + w * width, (y, z), r * radius, n) for w, r in ((-0.5, 0.60), (-0.38, 1.0), (0.38, 1.0), (0.5, 0.60))]
    inlay.shell(p, rings, lambda band, k: TYRE, (hub, hub))


def spoked_wheel(p, at, radius, tyre, n=18, spokes=10, hub=0.030, rim=STEEL):
    """A tyre on a rim of V section, thin spokes that lean to either side of the hub in turn, and the hub. `tyre` is its width and height."""
    x, y, z = at
    half, deep = tyre[0] / 2, tyre[1]
    section = ((-half * 0.65, 0.0), (half * 0.65, 0.0), (half, deep), (0.0, deep + 0.022), (-half, deep))
    rings = [circle_at(x + dx, (y, z), radius - dr, n) for dx, dr in section]
    inlay.shell(p, rings + rings[:1], lambda band, k: rim if band in (2, 3) else TYRE)
    end = radius - deep - 0.010
    for k in range(spokes):
        a = 2 * pi * (k + 0.5) / spokes
        side = hub * 0.8 * (1 if k % 2 else -1)
        rod(p, STEEL, (x + side, y + 0.014 * cos(a), z + 0.014 * sin(a)), (x, y + end * cos(a), z + end * sin(a)), 0.0026, n=3)
    lathe(p, DARK, [(x - hub, 0.020), (x + hub, 0.020)], centre=(y, z), axis="x", n=6)


def spin(p, role, at, on=None):
    return p.part(role, pivot=at, kind="spin", axis="x", limit=360.0, on=on)


def caster(p, side, pivot, radius, width, trail, colour=STEEL, n=10):
    """A wheel in a fork that swivels about an upright pin; the wheel follows `trail` behind the pin, as it does going forward."""
    x, y, top = pivot
    role, axle = f"Caster_{letter(side)}", (x, y + trail, radius)
    gap = width / 2 + 0.007
    with p.part(role, pivot=pivot, kind="spin", axis="z", limit=360.0):
        lathe(p, STEEL, [(radius * 2 + 0.006, 0.011), (top + 0.012, 0.011)], centre=(x, y), n=6)
        block(p, colour, (x - gap - 0.005, y - 0.017, radius * 2 + 0.006), (x + gap + 0.005, y + 0.017 + trail * 0.4, radius * 2 + 0.020))
        for way in SIDES:
            rod(p, colour, (x + way * gap, y + trail * 0.25, radius * 2 + 0.012), (x + way * gap, *axle[1:]), 0.009, n=4)
        lathe(p, DARK, [(x - gap - 0.008, 0.008), (x + gap + 0.008, 0.008)], centre=axle[1:], axis="x", n=4)
    with spin(p, f"Wheel_F{letter(side)}", axle, on=role):
        solid_wheel(p, axle, radius, width, n=n)


def mudguard(p, colour, centre, radius, half, start, end, steps):
    """A strip over a wheel from one angle to another (degrees, 0 behind the axle and 90 above it), its edges turned down."""
    y, z = centre
    rings = []
    for k in range(steps + 1):
        a = radians(start + (end - start) * k / steps)
        rings.append([(x, y + r * cos(a), z + r * sin(a)) for x, r in
                      ((-half, radius), (-half * 0.6, radius + 0.014), (half * 0.6, radius + 0.014), (half, radius))])
    skin(p, colour, rings)


def along(base, axis, rise):
    """The point of a steering axis `rise` higher than `base`."""
    return tuple(b + a * rise / axis[2] for b, a in zip(base, axis))


def leaning(degrees):
    """A steering axis that leans back from upright by so many degrees."""
    return (0.0, round(sin(radians(degrees)), 8), round(cos(radians(degrees)), 8))


def steering(p, pivot, axis, limit):
    return p.part("Steering", pivot=pivot, kind="hinge", axis=axis, limit=limit)


def open_box(p, colour, low, high, wall=0.008, flare=0.0):
    """A basket: four walls and a floor; `low` and `high` are its outer corners at the rim, the foot is drawn in by `flare`."""
    def ring(z, inset):
        return [(low[0] + inset, low[1] + inset, z), (high[0] - inset, low[1] + inset, z), (high[0] - inset, high[1] - inset, z),
                (low[0] + inset, high[1] - inset, z)]
    skin(p, colour, [ring(low[2], flare), ring(high[2], 0.0), ring(high[2], wall), ring(low[2] + wall, flare + wall)])


# ===== City bike ====================================================================================================
def _bike_frame(p, bottom, seat_top, rear):
    """Two low tubes to step over, the seat tube with its post, the stays to the rear axle."""
    sweep(p, TEAL, [(0, -0.322, 0.805), (0, -0.215, 0.585), (0, -0.075, 0.405), bottom], [0.020, 0.020, 0.019, 0.019], n=5)
    sweep(p, TEAL, [(0, -0.300, 0.865), (0, -0.155, 0.650), (0, 0.000, 0.535), (0, 0.147, 0.525)], 0.013, n=4)
    rod(p, TEAL, bottom, seat_top, 0.017, n=5)
    rod(p, STEEL, seat_top, (0, 0.251, 0.885), 0.0125, n=5)
    lathe(p, TEAL, [(-0.064, 0.024), (0.055, 0.024)], centre=bottom[1:], axis="x", n=6)
    for s in SIDES:
        rod(p, TEAL, (s * 0.030, bottom[1], bottom[2]), (s * 0.052, *rear), 0.009, n=3)
        sweep(p, TEAL, [(s * 0.008, seat_top[1] - 0.004, seat_top[2] - 0.016), (s * 0.036, 0.262, 0.680), (s * 0.052, *rear)], 0.0085, n=3)
    lathe(p, DARK, [(-0.068, 0.009), (0.060, 0.009)], centre=rear, axis="x", n=6)


def _bike_rear(p, rear):
    """Mudguard, chain case, carrier and lamp at the back."""
    mudguard(p, TEAL, rear, 0.370, 0.026, -8, 162, 7)
    rod(p, TEAL, (0, 0.168, 0.600), (0, 0.232, 0.550), 0.009, n=4)
    for s in SIDES:
        rod(p, STEEL, (s * 0.052, *rear), (s * 0.022, 0.910, 0.350), 0.004, n=3)
        rod(p, STEEL, (s * 0.056, *rear), (s * 0.056, 0.640, 0.765), 0.005, n=3)
        rod(p, STEEL, (s * 0.056, 0.270, 0.768), (s * 0.056, 0.830, 0.768), 0.007, n=3)
    for y in (0.300, 0.560, 0.815):
        rod(p, STEEL, (-0.056, y, 0.768), (0.056, y, 0.768), 0.005, n=3)
    rod(p, STEEL, (0, 0.205, 0.735), (0, 0.302, 0.768), 0.006, n=4)
    block(p, REAR, (-0.030, 0.811, 0.750), (0.030, 0.846, 0.786))
    case = [(0.090, 0.402), (0.545, 0.396), (0.588, 0.350), (0.545, 0.304), (0.090, 0.186), (0.010, 0.212), (-0.026, 0.290),
            (0.010, 0.376)]
    prism(p, TEAL, case, -0.0760, -0.0625, plane="x")


def saddle(p):
    """A wide sprung saddle: broad behind, a nose in front."""
    outline = [(0.075, 0.395), (0.092, 0.350), (0.070, 0.290), (0.026, 0.235), (0.018, 0.140), (-0.018, 0.140), (-0.026, 0.235),
               (-0.070, 0.290), (-0.092, 0.350), (-0.075, 0.395)]
    small = lib.inset(lib.counter_clockwise(outline), 0.012)
    full = lib.counter_clockwise(outline)
    skin(p, LEATHER, [[(x, y, 0.875) for x, y in small], [(x, y, 0.900) for x, y in full], [(x, y, 0.922) for x, y in small]])


def _bike_front(p, pivot, axis, axle):
    """What turns with the handlebar: fork, mudguard, stem, bar, lamp and basket."""
    crown, top = along(pivot, axis, -0.160), along(pivot, axis, 0.125)
    rod(p, STEEL, crown, top, 0.0140, n=5)
    block(p, TEAL, (-0.049, crown[1] - 0.016, crown[2] - 0.016), (0.049, crown[1] + 0.016, crown[2] + 0.014))
    for s in SIDES:
        sweep(p, TEAL, [(s * 0.040, crown[1], crown[2]), (s * 0.046, -0.462, 0.455), (s * 0.048, *axle)], [0.012, 0.011, 0.009], n=4)
        rod(p, STEEL, (s * 0.048, *axle), (s * 0.022, axle[0] + 0.366 * cos(0.35), axle[1] - 0.366 * sin(0.35)), 0.004, n=3)
    lathe(p, DARK, [(-0.056, 0.009), (0.056, 0.009)], centre=axle, axis="x", n=6)
    mudguard(p, TEAL, axle, 0.370, 0.026, -24, 126, 6)
    rod(p, TEAL, crown, (0, -0.378, 0.690), 0.009, n=4)
    bar = [(0.310, -0.070, 1.055), (0.205, -0.118, 1.068), (0.075, -0.225, 1.050), (0.0, top[1], top[2])]
    sweep(p, STEEL, mirrored(bar), 0.012, n=4)
    for s in SIDES:
        rod(p, LEATHER, (s * 0.318, -0.0663, 1.0540), (s * 0.208, -0.1166, 1.0676), 0.0170, n=5)
    low, high = (-0.165, -0.560, 0.790), (0.165, -0.300, 0.990)
    open_box(p, WICKER, low, high, wall=0.010, flare=0.025)
    for s in SIDES:
        rod(p, STEEL, (s * 0.060, -0.232, 1.047), (s * 0.060, -0.306, 0.976), 0.006, n=3)
        rod(p, STEEL, (s * 0.048, *axle), (s * 0.090, -0.440, 0.794), 0.005, n=3)
    lathe(p, DARK, [(-0.470, 0.030), (-0.400, 0.022)], centre=(0.0, 0.748), axis="y", n=6)
    lathe(p, LAMP, [(-0.476, 0.026), (-0.468, 0.026)], centre=(0.0, 0.748), axis="y", n=6)
    rod(p, STEEL, (0, -0.405, 0.748), (0, crown[1], crown[2]), 0.007, n=4)


def crank_arms(p, bottom):
    """The crank's axle and its two arms, which lie level, the left one forward."""
    lathe(p, DARK, [(-0.094, 0.012), (0.094, 0.012)], centre=bottom[1:], axis="x", n=4)
    for s in SIDES:
        rod(p, STEEL, (s * 0.088, bottom[1] + s * 0.012, bottom[2]), (s * 0.088, bottom[1] - s * 0.170, bottom[2]), 0.0095, n=4)


def pedals(p, bottom):
    """A pedal on each arm of the crank, with the places of a rider's feet on them and hands on the bar over them."""
    for s in SIDES:
        pedal = (s * 0.145, bottom[1] - s * 0.165, bottom[2])
        with spin(p, f"Pedal_{letter(s)}", pedal, on="Crank"):
            p.box(BLACK, pedal, (0.088, 0.085, 0.024))
            rod(p, STEEL, (s * 0.084, *pedal[1:]), (s * 0.110, *pedal[1:]), 0.006, n=4)
        p.slot(f"Foot_{letter(s)}", (pedal[0], pedal[1], pedal[2] + 0.012), FOOT, f"Pedal_{letter(s)}")
        p.slot(f"Hand_{letter(s)}", (s * 0.262, -0.092, 1.061), GRIP, "Steering")


@piece("CityBike")
def city_bike():
    """A low-step city bike with 28 inch wheels, mudguards, a chain case, a carrier and a basket."""
    p = Prop("GV_CityBike_01")
    r, front, rear = 0.350, (-0.545, 0.350), (0.545, 0.350)
    bottom, seat_top = (0.0, 0.079, 0.290), (0.0, 0.211, 0.750)
    axis, pivot = leaning(20), (0.0, -0.281, 0.915)
    _bike_frame(p, bottom, seat_top, rear)
    rod(p, TEAL, along(pivot, axis, -0.145), pivot, 0.0225, n=5)
    _bike_rear(p, rear)
    saddle(p)
    with steering(p, pivot, axis, 40.0):
        _bike_front(p, pivot, axis, front)
    with spin(p, "Wheel_Front", (0.0, *front), on="Steering"):
        spoked_wheel(p, (0.0, *front), r, (0.040, 0.036))
    with spin(p, "Wheel_Rear", (0.0, *rear)):
        spoked_wheel(p, (0.0, *rear), r, (0.040, 0.036))
    with spin(p, "Crank", bottom):
        crank_arms(p, bottom)
    pedals(p, bottom)
    with p.part("Kickstand", pivot=(0.066, 0.490, 0.338), kind="hinge", axis="x", limit=-98.0):
        rod(p, STEEL, (0.048, 0.490, 0.338), (0.074, 0.490, 0.338), 0.011)
        sweep(p, STEEL, [(0.070, 0.488, 0.338), (0.096, 0.790, 0.386), (0.108, 0.812, 0.388)], 0.007, n=4)
    p.slot("Seat_1", (0.0, 0.315, 0.922 + HIP), (0.4, 0.4, 0.9))
    return p


# ===== Electric stand-up scooter ====================================================================================
@piece("EScooter")
def e_scooter():
    """An electric kick scooter as shared in cities: a battery deck, a stem with a display, 10 inch tyres."""
    p = Prop("GV_EScooter_01")
    r, front, rear = 0.127, (-0.473, 0.127), (0.473, 0.127)
    axis, pivot = leaning(13), (0.0, -0.433, 0.330)
    deck = chamfered(0.0, -0.010, 0.085, 0.280, 0.030)
    prism(p, ORANGE, deck, 0.105, 0.170, bevel=0.012)
    prism(p, BLACK, chamfered(0.0, 0.005, 0.068, 0.240, 0.022), 0.160, 0.173)
    neck = [(-0.240, 0.140, 0.055, 0.028), (-0.318, 0.235, 0.034, 0.026), (-0.423, 0.374, 0.026, 0.022)]
    lean = Vector((0.0, 0.70, 0.71))
    skin(p, ORANGE, [[Vector((x * w, y, z)) + lean * (d * v) for x, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, z, w, d in neck])
    rod(p, DARK, along(pivot, axis, -0.030), along(pivot, axis, 0.070), 0.032, n=8)
    for s in SIDES:
        prism(p, DARK, [(0.235, 0.112), (0.235, 0.152), (0.470, 0.143), (0.490, 0.127), (0.470, 0.111)], s * 0.043 - 0.006, s * 0.043 + 0.006, plane="x")
        p.box(REAR, (s * 0.0845, 0.180, 0.138), (0.006, 0.050, 0.018))
    lathe(p, STEEL, [(-0.053, 0.011), (0.053, 0.011)], centre=rear, axis="x", n=6)
    mudguard(p, BLACK, rear, 0.140, 0.036, 10, 165, 6)
    for s in SIDES:
        rod(p, DARK, (s * 0.043, 0.440, 0.127), (s * 0.033, 0.420, 0.262), 0.006, n=4)
    p.box(REAR, (0.0, 0.606, 0.200), (0.050, 0.030, 0.024), rot=(-25, 0, 0))
    with steering(p, pivot, axis, 45.0):
        crown, top = along(pivot, axis, -0.045), along(pivot, axis, 0.820)
        rod(p, ORANGE, along(pivot, axis, 0.062), top, 0.024, n=8)
        rod(p, DARK, crown, pivot, 0.018)
        block(p, DARK, (-0.056, crown[1] - 0.026, crown[2] - 0.012), (0.056, crown[1] + 0.012, crown[2] + 0.012))
        for s in SIDES:
            rod(p, DARK, (s * 0.047, crown[1], crown[2]), (s * 0.047, *front), 0.013, n=5)
        lathe(p, STEEL, [(-0.062, 0.011), (0.062, 0.011)], centre=front, axis="x", n=6)
        mudguard(p, BLACK, front, 0.136, 0.034, 62, 158, 4)
        bar = [(0.275, top[1] + 0.045, top[2] + 0.008), (0.150, top[1] + 0.010, top[2] + 0.012), (0.0, top[1], top[2])]
        sweep(p, DARK, mirrored(bar), 0.0125, n=6)
        for s in SIDES:
            rod(p, BLACK, (s * 0.280, bar[0][1] + 0.0014, bar[0][2]), (s * 0.160, top[1] + 0.0128, top[2] + 0.0117), 0.0175)
            sweep(p, STEEL, [(s * 0.130, top[1] - 0.004, top[2] + 0.008), (s * 0.160, top[1] - 0.040, top[2] - 0.002), (s * 0.250, top[1] - 0.022, top[2] - 0.008)],
                  0.005, n=4)
            p.slot(f"Hand_{letter(s)}", (s * 0.220, top[1] + 0.030, top[2] + 0.010), GRIP, "Steering")
        p.box(BLACK, (0.0, top[1] + 0.004, top[2] + 0.020), (0.070, 0.110, 0.036), rot=(20, 0, 0))
        lamp = along(pivot, axis, 0.700)
        p.box(BLACK, (0.0, lamp[1] - 0.026, lamp[2]), (0.046, 0.040, 0.050))
        p.box(LAMP, (0.0, lamp[1] - 0.047, lamp[2]), (0.036, 0.008, 0.038))
    for role, at, on in (("Wheel_Front", front, "Steering"), ("Wheel_Rear", rear, None)):
        with spin(p, role, (0.0, *at), on=on):
            solid_wheel(p, (0.0, *at), r, 0.062, hub=DARK, n=16)
    with p.part("Kickstand", pivot=(0.070, -0.170, 0.106), kind="hinge", axis="x", limit=-80.0):
        rod(p, STEEL, (0.060, -0.170, 0.106), (0.092, -0.170, 0.106), 0.009)
        sweep(p, STEEL, [(0.084, -0.170, 0.104), (0.094, -0.084, 0.092), (0.108, -0.072, 0.092)], 0.006, n=4)
    p.slot("Foot_L", (0.020, -0.140, 0.173), FOOT)
    p.slot("Foot_R", (-0.020, 0.142, 0.173), FOOT)
    return p


# ===== Mobility scooter =============================================================================================
def _scooter_seat(p, top):
    """A padded chair on a post: seat, raked back, two arms hinged from the back's frame."""
    lathe(p, DARK, [(0.400, 0.034), (top - 0.090, 0.030)], centre=(0.0, 0.230), n=8)
    block(p, DARK, (-0.170, 0.040, top - 0.100), (0.170, 0.420, top - 0.076))
    block(p, GREY, (-0.225, -0.020, top - 0.080), (0.225, 0.410, top), cut=0.030)
    back = [(0.370, top - 0.030), (0.435, top + 0.420), (0.455, top + 0.460), (0.490, top + 0.470), (0.515, top + 0.450), (0.460, top - 0.030)]
    prism(p, GREY, back, -0.215, 0.215, bevel=0.022, plane="x")
    for s in SIDES:
        sweep(p, DARK, [(s * 0.190, 0.458, top + 0.170), (s * 0.262, 0.458, top + 0.170), (s * 0.262, 0.390, top + 0.180)], 0.013, n=5)
        block(p, BLACK, (s * 0.262 - 0.027, 0.060, top + 0.172), (s * 0.262 + 0.027, 0.410, top + 0.206), cut=0.012)


def _tiller(p, pivot, axis, front):
    """What the rider steers: fork and mudguard below, the column with its control head, a loop of a handlebar, a lamp and a basket."""
    crown, head = along(pivot, axis, -0.045), along(pivot, axis, 0.620)
    rod(p, DARK, crown, along(pivot, axis, 0.100), 0.021)
    block(p, DARK, (-0.072, crown[1] - 0.030, crown[2] - 0.014), (0.072, crown[1] + 0.012, crown[2] + 0.012))
    for s in SIDES:
        rod(p, DARK, (s * 0.061, crown[1], crown[2]), (s * 0.061, *front), 0.013, n=5)
    lathe(p, STEEL, [(-0.076, 0.012), (0.076, 0.012)], centre=front, axis="x", n=6)
    mudguard(p, RED, front, 0.140, 0.052, 60, 172, 5)
    low, mid = along(pivot, axis, 0.085), along(pivot, axis, 0.330)
    column = [(low, 0.050, 0.040), (mid, 0.036, 0.032), (head, 0.060, 0.042)]
    skin(p, RED, [[(x * w, c[1] + y * d, c[2]) for x, y in chamfered(0.0, 0.0, 1.0, 1.0, 0.45)] for c, w, d in column])
    dash = [(head[1] - 0.070, head[2] - 0.030), (head[1] + 0.090, head[2] - 0.040), (head[1] + 0.100, head[2] - 0.005), (head[1] - 0.060, head[2] + 0.055)]
    prism(p, BLACK, dash, -0.100, 0.100, bevel=0.012, plane="x")
    loop = [(0.0, head[1] - 0.030, head[2] + 0.005), (0.150, head[1] - 0.030, head[2] + 0.015), (0.245, head[1] + 0.020, head[2] + 0.015),
            (0.250, head[1] + 0.090, head[2] + 0.005), (0.160, head[1] + 0.125, head[2] - 0.010), (0.085, head[1] + 0.060, head[2] - 0.010)]
    for s in SIDES:
        sweep(p, BLACK, [(s * x, y, z) for x, y, z in loop], 0.014, n=5)
        p.slot(f"Hand_{letter(s)}", (s * 0.248, head[1] + 0.055, head[2] + 0.010), GRIP, "Steering")
    lamp = along(pivot, axis, 0.470)
    p.box(DARK, (0.0, lamp[1] - 0.045, lamp[2] + 0.020), (0.080, 0.040, 0.060))
    p.box(LAMP, (0.0, lamp[1] - 0.066, lamp[2] + 0.020), (0.066, 0.010, 0.046))
    low_y, rim = mid[1] - 0.300, mid[2] + 0.075
    open_box(p, DARK, (-0.170, low_y, rim - 0.190), (0.170, low_y + 0.215, rim), wall=0.010, flare=0.022)
    rod(p, STEEL, (0.0, mid[1], rim - 0.060), (0.0, low_y + 0.205, rim - 0.060), 0.014, n=5)


@piece("MobilityScooter")
def mobility_scooter():
    """A three-wheeled mobility scooter: a seat on the motor's cover, a flat floor for the feet, the front wheel turned by the tiller."""
    p = Prop("GV_MobilityScooter_01")
    r, front, rear = 0.127, (-0.440, 0.127), (0.345, 0.127)
    axis, pivot = leaning(14), (0.0, -0.400, 0.335)
    block(p, DARK, (-0.145, 0.120, 0.106), (0.145, 0.500, 0.300), cut=0.030)
    floor = [(0.215, 0.100), (0.215, -0.150), (0.120, -0.270), (-0.120, -0.270), (-0.215, -0.150), (-0.215, 0.100)]
    prism(p, RED, floor, 0.086, 0.136, bevel=0.010)
    prism(p, BLACK, [(0.190, 0.075), (0.190, -0.140), (0.108, -0.240), (-0.108, -0.240), (-0.190, -0.140), (-0.190, 0.075)], 0.126, 0.140)
    neck = [(-0.220, 0.105, 0.060, 0.030), (-0.292, 0.232, 0.042, 0.028), (-0.390, 0.376, 0.030, 0.024)]
    lean = Vector((0.0, 0.76, 0.65))
    skin(p, RED, [[Vector((x * w, y, z)) + lean * (d * v) for x, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, z, w, d in neck])
    rod(p, DARK, along(pivot, axis, -0.030), along(pivot, axis, 0.080), 0.034, n=8)
    cover = [(0.040, 0.100), (0.050, 0.290), (0.085, 0.405), (0.120, 0.425), (0.470, 0.425), (0.540, 0.390), (0.570, 0.280), (0.545, 0.262), (0.160, 0.262), (0.110, 0.100)]
    prism(p, RED, cover, -0.262, 0.262, bevel=0.022, plane="x")
    for s in SIDES:
        p.box(REAR, (s * 0.190, 0.563, 0.325), (0.060, 0.030, 0.034))
        with spin(p, f"Wheel_R{letter(s)}", (s * 0.222, *rear)):
            solid_wheel(p, (s * 0.222, *rear), r, 0.078, n=16)
    lathe(p, STEEL, [(-0.200, 0.016), (0.200, 0.016)], centre=rear, axis="x", n=6)
    _scooter_seat(p, 0.620)
    with steering(p, pivot, axis, 35.0):
        _tiller(p, pivot, axis, front)
    with spin(p, "Wheel_Front", (0.0, *front), on="Steering"):
        solid_wheel(p, (0.0, *front), r, 0.078, n=16)
    p.slot("Seat_1", (0.0, 0.240, 0.620 + HIP), (0.5, 0.5, 0.9))
    for s in SIDES:
        p.slot(f"Foot_{letter(s)}", (s * 0.100, -0.110, 0.140), FOOT)
    return p


# ===== Wheelchair ===================================================================================================
def _chair_side(p, s, seat):
    """One side of the folding frame: push handle, back post, lower rail, front post and seat rail in one tube; the arm; the footrest."""
    x = s * 0.226
    sweep(p, BLUE, [(x, 0.335, 0.905), (x, 0.262, 0.915), (x, 0.232, 0.885), (x, 0.222, 0.215), (x, 0.190, 0.185), (x, -0.262, 0.240),
                    (x, -0.292, 0.270), (x, -0.292, 0.440), (x, -0.262, seat - 0.022), (x, 0.222, seat - 0.022)], 0.013, n=4)
    rod(p, BLACK, (x, 0.372, 0.9000), (x, 0.272, 0.9137), 0.0180, n=5)
    sweep(p, BLUE, [(x, -0.160, seat - 0.022), (x, -0.160, 0.700), (x, -0.130, 0.724), (x, 0.226, 0.724)], 0.011, n=4)
    lock = [(s * 0.284, -0.079, 0.440), (s * 0.240, -0.078, 0.462), (s * 0.256, -0.115, 0.605)]
    sweep(p, STEEL, lock, 0.007, n=3)                 # the lever that locks the big wheel, its foot in front of the tyre
    p.box(DARK, (x, 0.030, (seat + 0.712) / 2), (0.006, 0.370, 0.712 - seat))
    block(p, BLACK, (x - 0.026, -0.155, 0.730), (x + 0.026, 0.165, 0.760))
    sweep(p, STEEL, [(x, -0.290, 0.420), (x, -0.345, 0.400), (s * 0.196, -0.430, 0.170), (s * 0.190, -0.452, 0.118)], 0.011, n=4)
    block(p, DARK, (min(s * 0.040, s * 0.205), -0.545, 0.105), (max(s * 0.040, s * 0.205), -0.420, 0.119))


@piece("Wheelchair")
def wheelchair():
    """A folding wheelchair: 24 inch wheels with push rims behind, 8 inch casters in front, a sling seat and back, arms and footplates."""
    p = Prop("GV_Wheelchair_01")
    seat, r, rear = 0.490, 0.305, (0.215, 0.305)
    for s in SIDES:
        _chair_side(p, s, seat)
        caster(p, s, (s * 0.226, -0.262, 0.228), 0.098, 0.030, 0.034)
        wheel = (s * 0.277, *rear)
        rod(p, DARK, (s * 0.214, *rear), (s * 0.290, *rear), 0.010)
        with spin(p, f"Wheel_R{letter(s)}", wheel):
            spoked_wheel(p, wheel, r, (0.026, 0.026), n=16, spokes=8, hub=0.022)
            rim = [(s * 0.312, rear[0] + 0.262 * cos(pi * k / 8), rear[1] + 0.262 * sin(pi * k / 8)) for k in range(16)]
            sweep(p, STEEL, rim, 0.0085, n=3, closed=True)
            for k in range(3):
                a = pi / 2 + 2 * pi * k / 3
                rod(p, STEEL, (s * 0.280, rear[0] + 0.262 * cos(a), rear[1] + 0.262 * sin(a)), (s * 0.312, rear[0] + 0.262 * cos(a), rear[1] + 0.262 * sin(a)), 0.005, n=3)
        rod(p, STEEL, (s * 0.222, 0.030, 0.212), (-s * 0.222, 0.030 + s * 0.020, seat - 0.024), 0.010, n=3)
        p.slot(f"Hand_{letter(s)}", (s * 0.226, 0.322, 0.907), GRIP)
        p.slot(f"Foot_{letter(s)}", (s * 0.120, -0.440, 0.119), FOOT)
    block(p, BLACK, (-0.232, -0.235, seat - 0.014), (0.232, 0.212, seat))
    p.box(BLACK, (0.0, 0.228, 0.693), (0.4345, 0.012, 0.400))
    p.slot("Seat_1", (0.0, 0.080, seat + HIP), (0.45, 0.5, 0.9))
    return p


# ===== Rolling walker ===============================================================================================
@piece("Rollator")
def rollator():
    """A four-wheeled walker, pushed from behind: brake levers under the grips, a seat to rest on facing back, a back strap and a pouch."""
    p = Prop("GV_Rollator_01")
    for s in SIDES:
        x = s * 0.250
        sweep(p, GREEN, [(x, 0.200, 0.868), (x, 0.130, 0.868), (x, 0.088, 0.840), (x, -0.232, 0.245), (x, -0.240, 0.212)], 0.013, n=6)
        rod(p, BLACK, (x, 0.305, 0.868), (x, 0.170, 0.868), 0.018)
        rod(p, GREEN, (x, -0.030, 0.620), (x, 0.222, 0.190), 0.012)
        rod(p, GREEN, (x, -0.082, 0.508), (x, 0.040, 0.508), 0.011, n=5)
        sweep(p, STEEL, [(x, 0.150, 0.860), (x, 0.172, 0.826), (x, 0.290, 0.818)], 0.006, n=4)
        sweep(p, BLACK, [(x + s * 0.008, 0.158, 0.846), (x + s * 0.024, 0.070, 0.740), (x + s * 0.018, 0.060, 0.500), (x + s * 0.008, 0.252, 0.222)], 0.0035, n=3)
        caster(p, s, (x, -0.240, 0.222), 0.095, 0.030, 0.030)
        axle = (x, 0.222, 0.095)
        for way in SIDES:
            rod(p, DARK, (x + way * 0.023, 0.222, 0.200), (x + way * 0.023, *axle[1:]), 0.009, n=4)
        block(p, DARK, (x - 0.032, 0.206, 0.196), (x + 0.032, 0.238, 0.212))
        block(p, BLACK, (x - 0.014, 0.234, 0.200), (x + 0.014, 0.264, 0.226))                   # the brake's shoe, over the tyre
        lathe(p, DARK, [(x - 0.032, 0.008), (x + 0.032, 0.008)], centre=axle[1:], axis="x", n=6)
        with spin(p, f"Wheel_R{letter(s)}", axle):
            solid_wheel(p, axle, 0.095, 0.030, n=12)
        p.slot(f"Hand_{letter(s)}", (x, 0.245, 0.868), GRIP)
    block(p, BLACK, (-0.242, -0.160, 0.500), (0.242, 0.120, 0.540), cut=0.014)
    block(p, GREY, (-0.190, -0.130, 0.300), (0.190, 0.060, 0.505), cut=0.018)
    strap = [(0.250, 0.030, 0.732), (0.240, -0.075, 0.752), (0.170, -0.150, 0.770), (0.0, -0.170, 0.775)]
    sweep(p, STEEL, mirrored(strap), 0.008, n=4)
    pad = [(0.175, -0.1475), (0.0, -0.1700)]
    path = pad + [(-x, y) for x, y in reversed(pad) if x]
    skin(p, BLACK, [[(x, y - 0.014, 0.745), (x, y + 0.014, 0.745), (x, y + 0.014, 0.802), (x, y - 0.014, 0.802)] for x, y in path])
    rod(p, GREEN, (-0.250, -0.190, 0.322), (0.250, -0.190, 0.322), 0.010, n=5)
    p.slot("Seat_1", (0.0, -0.010, 0.540 + HIP), (0.45, 0.4, 0.9))
    return p


# ===== Stroller =====================================================================================================
def _canopy(p, pivot, half, reach):
    """The folding hood: five hoops fanned out from one pin on each side, cloth over them."""
    hoops = []
    for degrees in (38, 66, 94, 122, 148):
        a = radians(degrees)
        out = [(half, 0.0), (half * 1.02, 0.50), (half * 0.80, 0.86), (half * 0.30, 1.0)]
        row = [(x, pivot[0] + reach * k * cos(a), pivot[1] + reach * k * sin(a)) for x, k in out]
        hoops.append(row + [(-x, y, z) for x, y, z in reversed(row)])
    p.quads(NAVY, hoops, thick=0.008, away_from=(0.0, *pivot))


def _stroller_seat(p):
    """The seat unit: footrest, seat and back in one padded bend, low side walls, a bumper bar."""
    bend = [(-0.345, 0.300), (-0.245, 0.480), (0.030, 0.450), (0.175, 0.930), (0.205, 0.920), (0.060, 0.420), (-0.235, 0.445), (-0.320, 0.285)]
    prism(p, GREY, bend, -0.160, 0.160, plane="x")
    wall = [(-0.215, 0.440), (0.055, 0.415), (0.205, 0.918), (0.150, 0.925), (0.030, 0.640), (-0.060, 0.580), (-0.205, 0.560)]
    for s in SIDES:
        prism(p, NAVY, wall, s * 0.167 - 0.009, s * 0.167 + 0.009, plane="x")
        rod(p, STEEL, (s * 0.170, 0.000, 0.538), (s * 0.244, 0.000, 0.538), 0.012, n=5)
    bar = [(0.170, -0.060, 0.560), (0.165, -0.190, 0.655), (0.120, -0.250, 0.675), (0.0, -0.265, 0.678)]
    sweep(p, BLACK, mirrored(bar), 0.014, n=5)


@piece("Stroller")
def stroller():
    """A baby stroller, pushed from behind, the child looking forward: a hooded seat on a tube frame, a basket underneath."""
    p = Prop("GV_Stroller_01")
    side = [(0.215, -0.395, 0.205), (0.222, -0.330, 0.235), (0.250, 0.430, 0.935), (0.245, 0.490, 0.985), (0.215, 0.515, 1.005)]
    sweep(p, STEEL, mirrored(side), 0.012, n=5)
    sweep(p, BLACK, mirrored([(0.248, 0.460, 0.960), (0.245, 0.490, 0.985), (0.215, 0.515, 1.005)]), 0.018, n=6)
    for s in SIDES:
        rod(p, STEEL, (s * 0.240, 0.070, 0.602), (s * 0.226, 0.335, 0.127), 0.012, n=5)
        rod(p, STEEL, (s * 0.218, -0.380, 0.212), (s * 0.228, 0.300, 0.190), 0.010, n=5)
        caster(p, s, (s * 0.215, -0.395, 0.204), 0.090, 0.036, 0.040)
        axle = (s * 0.266, 0.335, 0.127)
        with spin(p, f"Wheel_R{letter(s)}", axle):
            solid_wheel(p, axle, 0.127, 0.040, n=14)
        p.slot(f"Hand_{letter(s)}", (s * 0.150, 0.515, 1.005), GRIP)
    rod(p, DARK, (-0.280, 0.335, 0.127), (0.280, 0.335, 0.127), 0.010)
    open_box(p, GREY, (-0.226, -0.270, 0.165), (0.226, 0.250, 0.290), wall=0.008, flare=0.030)
    _stroller_seat(p)
    _canopy(p, (0.110, 0.790), 0.184, 0.285)
    p.slot("Seat_1", (0.0, -0.030, 0.457 + 0.05), (0.30, 0.3, 0.55))
    return p


# ===== Dog leash ====================================================================================================
def strap(p, colour, points, half=0.010, thick=0.0016):
    """Flat webbing along a path in the plane of the walk, its width across it."""
    pts = [Vector(q) for q in points]
    rings = []
    for i, here in enumerate(pts):
        run = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        up = Vector((0.0, -run.z, run.y))
        rings.append([here + Vector((x, 0, 0)) + up * u for x, u in ((-half, -thick), (half, -thick), (half, thick), (-half, thick))])
    skin(p, colour, rings)


@piece("DogLeash")
def dog_leash():
    """A webbing leash as it hangs on a walk: from the loop round the walker's hand, 0.8 m up, to the snap hook at the collar of a dog half a
    metre tall, 1.2 m ahead. The ground is at the origin's height, with nothing of the leash on it."""
    p = Prop("GD_DogLeash_01")
    hand, collar = Vector((0.0, 0.600, 0.800)), Vector((0.0, -0.600, 0.520))
    steps = 9
    shares = [0.055 + 0.945 * k / steps for k in range(steps + 1)]
    line = [hand.lerp(collar, t) - Vector((0, 0, 0.44 * t * (1 - t))) for t in shares]
    strap(p, RED, line[:-1] + [line[-1] + Vector((0, 0.050, -0.010))])
    loop = [hand + Vector((0, dy, dz)) for dy, dz in ((-0.060, -0.040), (-0.030, 0.010), (0.010, 0.038), (0.048, 0.030), (0.062, -0.004), (0.048, -0.040),
                                                     (0.010, -0.050), (-0.030, -0.042), (-0.064, -0.0438))]
    strap(p, RED, loop)
    p.box(BLACK, (0.0, 0.530, 0.752), (0.024, 0.034, 0.011), rot=(33, 0, 0))
    end = line[-1]
    rod(p, STEEL, end + Vector((0, 0.058, -0.011)), end + Vector((0, 0.030, -0.006)), 0.0085)
    ring = [end + Vector((0, 0.008 + 0.026 * cos(2 * pi * k / 8), -0.001 + 0.016 * sin(2 * pi * k / 8))) for k in range(8)]
    sweep(p, STEEL, ring, 0.0042, n=4, closed=True)
    p.slot("Hand", tuple(hand), GRIP)
    p.slot("Collar", tuple(end), (0.05, 0.05, 0.05))
    return p


FACING = {"GV_Rollator_01": 180}                       # degrees from the model's front: who rests on a walker looks back


def face_seats():
    """Say which way the sitter on every seat looks, as the cars do (written with the other facts by lib.run)."""
    for name, known in props_lib.INTERACTIONS.items():
        for slot, seat in known["slots"].items():
            if slot.startswith("Seat_"):
                seat["facing"] = FACING.get(name, 0)


if __name__ == "__main__":
    lib.run(PIECES, "Vehicles")
    face_seats()
    props_lib.write_interactions()
