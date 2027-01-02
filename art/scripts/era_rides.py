"""Two things people ride in the street of other times: a balloon-tired cruiser of the 1950s and a stand-up scooter of a neon future that hovers
(docs/assets/briefs/rides.md).

Run through tools/build_site_assets.py, group "era_rides". They take the places of the city bike and the electric scooter of rides.py: the same
origin, facing, part names and places for hands, hips and feet, so that a rider fits both.
"""

import sys
from math import cos, pi, radians, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_inlay as inlay
import fresh_lib as lib
import rides
from era_shapes import CHROME
from fresh_lib import Prop, block, chamfered, lathe, prism, rod, skin, sweep
from rides import BLACK, DARK, FOOT, GRIP, HIP, LAMP, RED, REAR, SIDES, STEEL, TYRE, along, leaning, letter, mirrored, spin

WALL, CREAM, REFLECTOR = "paint_white", "enamel_cream", "book_red"
LAMP_AT = 0.717                          # m, the height of the headlight
SHELL, CYAN, VIOLET = "alien_dark", "glow_cyan", "alien_violet"
FENDER_LIP, TANK = 0.342, 0.028          # m: how far from the axle a fender ends; half the width of the tank

PIECES, piece = lib.registry()


# ===== The cruiser ==================================================================================================
def balloon_wheel(p, at, radius, n=16, spokes=8):
    """A fat tire with a white wall on a bright rim: 26 x 2.125 inches."""
    x, y, z = at
    section = ((0.0, 0.0), (0.027, 0.018), (0.021, 0.050), (0.0, 0.072), (-0.021, 0.050), (-0.027, 0.018))
    colours = (TYRE, WALL, CHROME, CHROME, WALL, TYRE)
    rings = [rides.circle_at(x + dx, (y, z), radius - drop, n) for dx, drop in section]
    inlay.shell(p, rings + rings[:1], lambda band, k: colours[band])
    for k in range(spokes):
        a = 2 * pi * (k + 0.5) / spokes
        side = 0.024 * (1 if k % 2 else -1)
        rod(p, STEEL, (x + side, y + 0.014 * cos(a), z + 0.014 * sin(a)), (x, y + (radius - 0.068) * cos(a), z + (radius - 0.068) * sin(a)), 0.0028, n=3)
    lathe(p, CHROME, [(x - 0.032, 0.022), (x + 0.032, 0.022)], centre=(y, z), axis="x", n=4)


def _fender(p, centre, start, end, steps=6):
    """A deep fender with sides down to the tire, from one angle to another (degrees, 0 behind the axle and 90 above it)."""
    y, z = centre
    profile = ((-0.042, FENDER_LIP), (-0.041, 0.364), (-0.022, 0.379), (0.022, 0.379), (0.041, 0.364), (0.042, FENDER_LIP))
    angles = [radians(start + (end - start) * k / steps) for k in range(steps + 1)]
    skin(p, CHROME, [[(x, y + r * cos(a), z + r * sin(a)) for x, r in profile] for a in angles])


def _tank(p):
    """The tank between the two long tubes, a pale dart in the paint of each side."""
    outline = lib.counter_clockwise([(-0.292, 0.846), (-0.130, 0.843), (0.040, 0.800), (0.130, 0.752), (0.110, 0.634), (0.010, 0.686), (-0.170, 0.748), (-0.322, 0.770)])
    dart = lib.counter_clockwise([(-0.258, 0.822), (-0.130, 0.816), (0.062, 0.745), (-0.130, 0.776), (-0.262, 0.796)])
    inlay.shell(p, [[(x, *q) for q in outline] for x in (-TANK, TANK)], lambda band, k: RED)
    for s in SIDES:
        face, mark = ([(s * y, z) for y, z in line][::s] for line in (outline, dart))
        inlay.inlay(p, RED, face, inlay.plane((s * TANK, 0.0, 0.0), (0.0, s, 0.0), (0.0, 0.0, 1.0)), [(CREAM, mark)])


def _cruiser_frame(p, bottom, seat_top, rear):
    """The cantilever frame: a top tube and a lower one in one sweep from the head to the seat tube, where the lower one parts and runs on to the
    rear axle; the down tube, the seat tube and the chain stays; and the tank between the two."""
    top = [(-0.288, 0.855), (-0.130, 0.852), (0.050, 0.806), (seat_top[1], seat_top[2] - 0.020)]
    low = [(-0.322, 0.765), (-0.170, 0.738), (0.010, 0.676), (0.176, 0.590)]
    for line in (top, low):
        sweep(p, RED, [(0.0, *q) for q in line], 0.0155, n=4)
    sweep(p, RED, [(0.0, -0.328, 0.752), (0.0, -0.235, 0.560), (0.0, -0.090, 0.390), bottom], 0.0170, n=4)
    rod(p, RED, bottom, seat_top, 0.0165, n=5)
    lathe(p, RED, [(-0.062, 0.027), (0.055, 0.027)], centre=bottom[1:], axis="x", n=6)
    for s in SIDES:
        sweep(p, RED, [(s * 0.010, 0.172, 0.592), (s * 0.057, 0.245, 0.545), (s * 0.056, *rear)], 0.0095, n=3)
        rod(p, RED, (s * 0.030, bottom[1], bottom[2]), (s * 0.055, *rear), 0.0095, n=3)
    lathe(p, DARK, [(-0.066, 0.010), (0.066, 0.010)], centre=rear, axis="x", n=4)
    _tank(p)


def _cruiser_drive(p, bottom, rear):
    """The chain on the rider's right and the long guard over it."""
    rod(p, DARK, (-0.066, bottom[1], bottom[2] - 0.078), (-0.066, rear[0], rear[1] - 0.034), 0.0040, n=3)     # the guard hides the upper run
    lathe(p, DARK, [(-0.0690, 0.036), (-0.0640, 0.036)], centre=rear, axis="x", n=6)
    guard = [(-0.030, 0.300), (-0.026, 0.350), (0.020, 0.394), (0.100, 0.404), (0.350, 0.388), (0.585, 0.366), (0.340, 0.350), (0.190, 0.322), (0.060, 0.345)]
    prism(p, RED, guard, -0.0765, -0.0715, plane="x")
    rod(p, STEEL, (-0.010, 0.110, 0.380), (-0.074, 0.110, 0.384), 0.006, n=3)
    rod(p, STEEL, (-0.050, rear[0], rear[1]), (-0.074, rear[0] - 0.010, rear[1] + 0.036), 0.005, n=3)


def _cruiser_saddle(p, seat_top):
    """The broad saddle on its post, two coil springs under the back."""
    rides.saddle(p)
    rod(p, CHROME, seat_top, (0.0, 0.258, 0.886), 0.0125, n=5)
    sweep(p, STEEL, [(0.058, 0.352, 0.822), (0.0, 0.246, 0.836), (-0.058, 0.352, 0.822)], 0.0075, n=3)
    for s in SIDES:
        lathe(p, CHROME, [(0.812, 0.011), (0.830, 0.022), (0.848, 0.012), (0.866, 0.022), (0.884, 0.011)], centre=(s * 0.056, 0.350), n=4)


def _cruiser_front(p, pivot, axis, axle):
    """What turns with the handlebar: fork with its truss rods, fender with the lamp on it, stem and the wide bar."""
    crown, top = along(pivot, axis, -0.118), along(pivot, axis, 0.150)
    rod(p, CHROME, crown, top, 0.0140, n=5)
    block(p, RED, (-0.071, crown[1] - 0.017, crown[2] - 0.016), (0.071, crown[1] + 0.017, crown[2] + 0.012))
    for s in SIDES:
        sweep(p, RED, [(s * 0.060, crown[1], crown[2]), (s * 0.060, -0.478, 0.450), (s * 0.060, *axle)], [0.0135, 0.0120, 0.0095], n=4)
        sweep(p, CHROME, [(s * 0.056, crown[1] - 0.008, crown[2] + 0.008), (s * 0.061, crown[1] - 0.070, crown[2] - 0.045), (s * 0.066, *axle)], 0.0045, n=3)
        rod(p, CHROME, (s * 0.060, *axle), (s * 0.043, axle[0] + 0.348 * cos(0.30), axle[1] - 0.348 * sin(0.30)), 0.0045, n=3)
    lathe(p, DARK, [(-0.072, 0.010), (0.072, 0.010)], centre=axle, axis="x", n=4)
    _fender(p, axle, -22, 142)
    rod(p, RED, crown, (0.0, axle[0] + 0.370 * cos(1.17), axle[1] + 0.370 * sin(1.17)), 0.010, n=3)
    lathe(p, CHROME, [(-0.690, 0.041), (-0.655, 0.044), (-0.500, 0.010)], centre=(0.0, LAMP_AT), axis="y", n=7)
    lathe(p, LAMP, [(-0.698, 0.028), (-0.688, 0.036)], centre=(0.0, LAMP_AT), axis="y", n=7)
    bar = [(0.312, -0.054, 1.056), (0.214, -0.126, 1.066), (0.130, -0.238, 1.056), (0.040, -0.262, 0.996), (0.0, top[1], top[2] - 0.004)]
    sweep(p, CHROME, mirrored(bar), 0.0125, n=4)
    for s in SIDES:
        rod(p, CREAM, (s * 0.320, -0.0481, 1.0552), (s * 0.222, -0.1201, 1.0652), 0.0180, n=5)


@piece("CruiserBike")
def cruiser_bike():
    """An American balloon-tired bicycle of the 1950s: cantilever frame with a tank, big bright fenders, one lamp in front, a reflector behind."""
    p = Prop("GV_CruiserBike_01")
    r, front, rear = 0.330, (-0.560, 0.330), (0.550, 0.330)
    bottom, seat_top = (0.0, 0.079, 0.290), (0.0, 0.208, 0.722)
    axis, pivot = leaning(22), (0.0, -0.300, 0.840)
    _cruiser_frame(p, bottom, seat_top, rear)
    rod(p, RED, along(pivot, axis, -0.100), along(pivot, axis, 0.045), 0.0225, n=5)
    _cruiser_drive(p, bottom, rear)
    _cruiser_saddle(p, seat_top)
    _fender(p, rear, -12, 168)
    rod(p, RED, (0.0, 0.176, 0.604), (0.0, 0.250, 0.566), 0.010, n=3)
    for s in SIDES:
        rod(p, CHROME, (s * 0.060, *rear), (s * 0.043, rear[0] + 0.348 * cos(0.1), rear[1] + 0.348 * sin(0.1)), 0.0045, n=3)
    lathe(p, CHROME, [(0.880, 0.045), (0.915, 0.047)], centre=(0.0, 0.475), axis="y", n=8)
    lathe(p, REFLECTOR, [(0.912, 0.041), (0.921, 0.036)], centre=(0.0, 0.475), axis="y", n=8)
    with rides.steering(p, pivot, axis, 40.0):
        _cruiser_front(p, pivot, axis, front)
    for role, at, on in (("Wheel_Front", front, "Steering"), ("Wheel_Rear", rear, None)):
        with spin(p, role, (0.0, *at), on=on):
            balloon_wheel(p, (0.0, *at), r)
    with spin(p, "Crank", bottom):
        rides.crank_arms(p, bottom)
        lathe(p, CHROME, [(-0.0685, 0.080), (-0.0635, 0.080)], centre=bottom[1:], axis="x", n=8)
    rides.pedals(p, bottom)
    with p.part("Kickstand", pivot=(0.050, 0.150, 0.290), kind="hinge", axis="x", limit=-96.0):
        rod(p, STEEL, (0.028, 0.150, 0.290), (0.074, 0.150, 0.290), 0.010, n=4)
        rod(p, STEEL, (0.068, 0.148, 0.290), (0.071, 0.436, 0.312), 0.0070, n=4)
    p.slot("Seat_1", (0.0, 0.315, 0.922 + HIP), (0.4, 0.4, 0.9))
    return p


# ===== The hovering scooter =========================================================================================
BOARD = 0.200                         # m, the top of the board


def hover_pad(p, y):
    """A flat lift pad under the board, lit below."""
    lathe(p, DARK, [(0.117, 0.072), (0.126, 0.078), (0.146, 0.078)], centre=(0.0, y), n=12)
    lathe(p, CYAN, [(0.110, 0.056), (0.120, 0.062)], centre=(0.0, y), n=12)


@piece("HoverScooter")
def hover_scooter():
    """A stand-up scooter without wheels: a slim board on two lift pads and a strip of light, a raked stem with a lamp, a tail fin."""
    p = Prop("GV_HoverScooter_01")
    axis, pivot = leaning(13), (0.0, -0.433, 0.330)
    stations = [(-0.615, 0.022, 0.168, 0.188), (-0.500, 0.078, 0.142, 0.198), (-0.300, 0.096, 0.134, BOARD), (0.300, 0.096, 0.134, BOARD),
                (0.480, 0.080, 0.142, BOARD), (0.615, 0.036, 0.166, 0.196)]

    def section(y, w, low, high):
        mid = low + (high - low) * 0.45
        return [(-w * 0.80, y, low), (w * 0.80, y, low), (w, y, mid), (w * 0.86, y, high), (-w * 0.86, y, high), (-w, y, mid)]
    skin(p, VIOLET, [section(*one) for one in stations])
    prism(p, BLACK, chamfered(0.0, 0.005, 0.070, 0.245, 0.022), 0.190, BOARD + 0.003)
    block(p, CYAN, (-0.016, -0.440, 0.120), (0.016, 0.440, 0.140))
    for s in SIDES:                                                          # and a line of light low on each side
        sweep(p, CYAN, [(s * 0.070, -0.470, 0.146), (s * 0.084, -0.300, 0.141), (s * 0.084, 0.300, 0.141), (s * 0.071, 0.470, 0.147)], 0.006, n=4)
    for y in (-0.380, 0.380):
        hover_pad(p, y)
    fin = [(0.440, 0.190), (0.560, 0.196), (0.625, 0.290), (0.590, 0.296)]
    for s in SIDES:
        prism(p, VIOLET, fin, s * 0.046 - 0.006, s * 0.046 + 0.006, plane="x")
    block(p, REAR, (-0.042, 0.592, 0.262), (0.042, 0.612, 0.284))
    neck = [(-0.300, 0.185, 0.056, 0.034), (-0.352, 0.258, 0.032, 0.028), (-0.424, 0.372, 0.025, 0.022)]
    skin(p, VIOLET, [[(x * w, y + 0.72 * d * v, z + 0.69 * d * v) for x, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, z, w, d in neck])
    rod(p, SHELL, along(pivot, axis, -0.030), along(pivot, axis, 0.070), 0.032, n=8)
    with rides.steering(p, pivot, axis, 45.0):
        _hover_stem(p, pivot, axis)
    p.slot("Foot_L", (0.020, -0.140, BOARD + 0.003), FOOT)
    p.slot("Foot_R", (-0.020, 0.142, BOARD + 0.003), FOOT)
    return p


def _hover_stem(p, pivot, axis):
    """What turns: the stem with a line of light up its front, the lamp, the bar with its grips and a screen."""
    top = along(pivot, axis, 0.820)
    rod(p, VIOLET, along(pivot, axis, 0.062), top, 0.024, n=8)
    low, high = along(pivot, axis, 0.160), along(pivot, axis, 0.600)
    sweep(p, CYAN, [(0.0, low[1] - 0.023, low[2]), (0.0, high[1] - 0.023, high[2])], 0.007, n=4)
    bar = [(0.275, top[1] + 0.045, top[2] + 0.008), (0.150, top[1] + 0.010, top[2] + 0.012), (0.0, top[1], top[2])]
    sweep(p, SHELL, mirrored(bar), 0.0140, n=6)
    for s in SIDES:
        rod(p, BLACK, (s * 0.280, bar[0][1] + 0.0014, bar[0][2]), (s * 0.160, top[1] + 0.0128, top[2] + 0.0117), 0.0185)
        lathe(p, CYAN, [(s * 0.279, 0.012), (s * 0.285, 0.012)][::s], centre=(bar[0][1] + 0.0025, bar[0][2]), axis="x", n=6)
        p.slot(f"Hand_{letter(s)}", (s * 0.220, top[1] + 0.030, top[2] + 0.010), GRIP, "Steering")
    p.box(SHELL, (0.0, top[1] + 0.004, top[2] + 0.018), (0.110, 0.090, 0.030), rot=(24, 0, 0))
    a = radians(24)
    p.box(CYAN, (0.0, top[1] + 0.004 - 0.016 * sin(a), top[2] + 0.018 + 0.016 * cos(a)), (0.084, 0.064, 0.004), rot=(24, 0, 0))
    lamp = along(pivot, axis, 0.690)
    p.box(SHELL, (0.0, lamp[1] - 0.030, lamp[2]), (0.120, 0.036, 0.044))
    p.box(LAMP, (0.0, lamp[1] - 0.049, lamp[2]), (0.104, 0.008, 0.026))


if __name__ == "__main__":
    lib.run(PIECES, "Vehicles")
    rides.face_seats()
    rides.props_lib.write_interactions()
