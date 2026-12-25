"""The US pumper (GV_Fire_Pumper_01): a cab-forward crew cab with a raised roof, a midship pump panel and a body of lockers under a
hose bed. Built by rescue_vehicles.py."""

import engines
import fresh_vehicles as fv
import props_lib
import rescue_parts as rp

HW, R = 1.25, 0.54
CAB_Y0, CAB_Y1 = -4.60, -2.00
FRONT_Y, REAR_Y = -2.95, 2.45
FLOOR, BELT, TOP = 1.05, 1.82, 2.66            # the cab's floor, window line and door heads
RED, STRIPE_COLOUR, INK = rp.US["fire_paint"]["red"]
STRIPE = [(1.34, 1.52, STRIPE_COLOUR)]
BRASS = rp.BRASS                               # fittings: not the lettering's gold, which a paint recolors


CAB_FRONT, CAB_REAR = (CAB_Y0 + 0.13, -3.62), (-3.44, -2.12)          # the two doorways, front and back edge


def _paint(p, s, x_out, a, b):
    """The stripe on a door, and the mirror's arms off the front one."""
    for lo, hi, colour in STRIPE:
        mark = fv.rect(a + 0.004, b - 0.004, lo, hi)
        fv.inlay(p, s, abs(x_out), (mark, [(colour, mark, [])]))
    if a < -4.0:                                                             # the mirror's arms off the front door
        for z in (BELT - 0.15, BELT - 0.06):
            fv._rod(p, fv.BLK, (s * (HW - 0.02), a + 0.07, BELT - 0.12), (s * (HW + 0.19), a + 0.02, z), 0.025)

def _frames(p, s, ya, yb):
    """The door's upright frame beside its window, leaning as the window does."""
    out = [(HW - 0.045, BELT), (HW - 0.09, TOP - 0.06)]
    fv.hexa(p, RED, *[[(s * (x - d), y, z) for x, z, d in ((out[0][0], out[0][1], 0), (out[1][0], out[1][1], 0),
                                                           (out[1][0], out[1][1], 0.03), (out[0][0], out[0][1], 0.03))]
                      for y in (ya, yb)])

def _front_door(p, s, x_out, a, b):
    _paint(p, s, x_out, a, b)
    _frames(p, s, CAB_FRONT[1] - 0.072, CAB_FRONT[1] - 0.003)

def _rear_door(p, s, x_out, a, b):
    _paint(p, s, x_out, a, b)
    _frames(p, s, CAB_REAR[0] - 0.028, CAB_REAR[0] + 0.102)
    _frames(p, s, CAB_REAR[1] - 0.092, CAB_REAR[1] - 0.003)


def _cab_wall(p, s, screen, wide):
    """One side of the cab's shell round its two doorways."""
    y0 = CAB_Y0
    fv.screen_pillar(p, RED, s, screen, wide, ((HW - 0.045, CAB_FRONT[0] + 0.07, BELT), (HW - 0.09, CAB_FRONT[0] + 0.26, TOP - 0.08)), 0.07)
    rp.skirt(p, s, HW, y0, CAB_FRONT[0] - 0.035, 0.62, 0.95, RED)
    for lo, hi, colour in rp.bands(0.95, BELT - 0.14, STRIPE, RED):
        rp.faced(p, colour, RED, (s * (HW - 0.06), s * HW), (y0, CAB_FRONT[0] - 0.035), (lo, hi))
        for a, b in ((CAB_FRONT[1] + 0.003, CAB_REAR[0] - 0.029), (CAB_REAR[1] + 0.003, CAB_Y1)):
            rp.faced(p, colour, RED, (s * (HW - 0.06), s * HW), (a, b), (lo, hi))
    for a, b in ((y0, CAB_FRONT[0] - 0.035), (CAB_FRONT[1] + 0.003, CAB_REAR[0] - 0.029), (CAB_REAR[1] + 0.003, CAB_Y1)):
        rings = [[(s * (HW - 0.06), y, BELT - 0.14), (s * HW, y, BELT - 0.14), (s * (HW - 0.042), y, BELT), (s * (HW - 0.061), y, BELT)]
                 for y in (a, b)]
        fv.hexa(p, RED, *rings)
    edge, arch = CAB_REAR[0] - 0.029, R + rp.ARCH_GAP                                # the post's foot follows the wheel's arch
    curve = [(y, R + (arch * arch - (y - FRONT_Y) ** 2) ** 0.5) for y in (FRONT_Y - arch + 0.015, edge - 0.04, edge)]
    fv.prism(p, RED, [(CAB_FRONT[1] + 0.003, 0.62), (curve[0][0] - 0.01, 0.62)] + curve + [(edge, 0.951), (CAB_FRONT[1] + 0.003, 0.951)],
             s * (HW - 0.06), s * HW)
    fv.span(p, RED, s * (HW - 0.06), s * HW, CAB_REAR[1] + 0.003, CAB_Y1, 0.62, 0.95)


def _cab_doors(p, s, side):
    """The inside of the A pillar, the fill over the wheel and the two doors of one side."""
    y0 = CAB_Y0
    fv.span(p, fv.BLK, s * (HW - 0.14), s * (HW - 0.125), CAB_REAR[1] - 0.02, CAB_REAR[1] + 0.02, BELT - 0.02, TOP - 0.05)   # the rear door's stop
    fv.prism(p, RED, [(y0 + 0.13, BELT), (y0 + 0.25, TOP - 0.06), (CAB_FRONT[0] + 0.3, TOP - 0.06), (CAB_FRONT[0] + 0.16, BELT)],        # inside the A pillar
             s * (HW - 0.17), s * (HW - 0.155))
    arch = R + rp.ARCH_GAP
    over = [CAB_REAR[0] + (CAB_REAR[1] - CAB_REAR[0]) * k / 10 for k in range(11)]
    under = [(y, max(0.72, R + max(0.0, arch * arch - (y - FRONT_Y) ** 2) ** 0.5)) for y in over]
    sill = R + arch + 0.065
    fill = [(CAB_REAR[0] - 0.029, under[0][1])] + under + [(CAB_REAR[1] + 0.003, under[-1][1]), (CAB_REAR[1] + 0.003, sill - 0.0004), (CAB_REAR[0] - 0.029, sill - 0.0004)]
    fv.prism(p, RED, fill, s * (HW - 0.06), s * HW)
    low = [(CAB_REAR[0], sill), (CAB_REAR[1], sill)]
    fv.door(p, f"{fv.FRONT_DOOR}{side}", s, RED, (s * (HW - fv.DOOR_R), CAB_FRONT[0], 1.3), [(CAB_FRONT[0], 0.72), (CAB_FRONT[1], 0.72)], [(y0, BELT), (CAB_Y1, BELT)],
            (HW - 0.045, HW - 0.09, TOP - 0.08, (CAB_FRONT[0] + 0.07, CAB_FRONT[0] + 0.26, CAB_FRONT[1] - 0.07, CAB_FRONT[1] - 0.07)), limit=75.0,
            mirror_at=(fv.BLK, HW + 0.16, CAB_FRONT[0] + 0.05, BELT - 0.16), extra=_front_door, sides=8)
    fv.door(p, f"Door_R{side}", s, RED, (s * (HW - fv.DOOR_R), CAB_REAR[0], 1.3), low,
            [(y0, BELT), (CAB_Y1, BELT)],
            (HW - 0.045, HW - 0.09, TOP - 0.08, (CAB_REAR[0] + 0.1, CAB_REAR[0] + 0.12, CAB_REAR[1] - 0.09, CAB_REAR[1] - 0.09)), limit=75.0,
            extra=_rear_door, sides=8)
    rp.arch_trim(p, s, HW, HW - 0.42, FRONT_Y, R, 0.62)
    fv.span(p, RED, s * (HW - 0.13), s * (HW - 0.02), y0 + 0.2, CAB_Y1, TOP - 0.06, TOP + 0.001)     # rail over the doors
    fv.span(p, RED, s * (HW - 0.1), s * HW, CAB_FRONT[1] + 0.003, CAB_REAR[0] - 0.029, BELT - 0.001, TOP - 0.02)
    fv.span(p, RED, s * (HW - 0.1), s * HW, CAB_REAR[1] + 0.003, CAB_Y1, BELT - 0.001, TOP - 0.02)
    fv.span(p, fv.TRIM, s * (HW - 0.28), s * (HW - 0.01), CAB_FRONT[0] + 0.02, CAB_FRONT[1] - 0.04, 0.56, 0.62)    # the step
    for y in (CAB_FRONT[0] + 0.1, CAB_FRONT[1] - 0.14):                                  # its irons off the frame
        fv.span(p, fv.DARK, s * 0.44, s * (HW - 0.27), y, y + 0.06, 0.565, 0.61)


def cab_shell(p):
    """Front panel with the grille, curved windscreen, sides with four doors, the raised roof and the bumper."""
    y0 = CAB_Y0
    screen = ((y0 + 0.02, BELT + 0.005), (y0 + 0.2, TOP - 0.008))
    wide = (HW - 0.1, HW - 0.15)
    for s, side in ((1, "L"), (-1, "R")):
        _cab_wall(p, s, screen, wide)
        _cab_doors(p, s, side)
    fv.pane(p, *wide, *screen, -1)
    for s in (-1, 1):
        fv._rod(p, fv.BLK, (s * 0.2, y0 - 0.02, BELT + 0.03), (s * 0.55, y0 + 0.07, BELT + 0.35), 0.018)
    # the raised roof
    rp.roof(p, RED, [(y0 + 0.17, HW - 0.15, TOP - 0.004, TOP + 0.05), (y0 + 0.42, HW - 0.02, TOP - 0.004, TOP + 0.14),
                     (-3.55, HW - 0.02, TOP - 0.004, TOP + 0.16), (-3.30, HW - 0.02, TOP - 0.004, TOP + 0.34),
                     (CAB_Y1 + 0.01, HW - 0.02, TOP - 0.004, TOP + 0.34)])
    fv.span(p, RED, -HW + 0.14, HW - 0.14, y0 + 0.17, y0 + 0.27, TOP - 0.03, TOP + 0.002)
    # the back wall of the cab
    fv.span(p, RED, -HW + 0.05, HW - 0.05, CAB_Y1 - 0.05, CAB_Y1, 0.95, TOP)
    front_panel(p)


def front_panel(p):
    y0 = CAB_Y0
    rp.panel(p, RED, "-y", y0, -HW, HW, 0.82, BELT + 0.01, deep=0.06)
    fv.span(p, fv.TRIM, -0.72, 0.72, y0 - 0.03, y0 + 0.002, 0.90, 1.66)
    fv.span(p, fv.BLK, -0.66, 0.66, y0 - 0.038, y0 - 0.028, 0.95, 1.61)
    for k in range(7):
        z = 0.98 + k * 0.095
        fv.plate(p, fv.TRIM, -0.65, 0.65, y0 - 0.052, z, z + 0.035, -1)
    for x in (-0.33, 0.0, 0.33):
        fv.span(p, fv.TRIM, x - 0.02, x + 0.02, y0 - 0.06, y0 - 0.036, 0.95, 1.61)
    rp.headlamps(p, HW - 0.24, y0 - 0.004, 1.02, 0.22, 0.17)
    rp.turn_lamps(p, HW - 0.24, y0 - 0.004, 1.02, 0.22, 0.17)
    fv.span(p, fv.TRIM, -HW - 0.02, HW + 0.02, y0 - 0.42, y0 - 0.17, 0.58, 0.86)             # the extended bumper
    fv.span(p, fv.DARK, -HW + 0.1, HW - 0.1, y0 - 0.19, y0 + 0.01, 0.80, 0.84)               # its tread deck
    for s in (-1, 1):
        fv.span(p, fv.DARK, s * 0.34, s * 0.46, y0 - 0.2, y0 + 0.4, 0.62, 0.74)
        fv.span(p, fv.TRIM, s * (HW - 0.12), s * (HW + 0.02), y0 - 0.2, y0 + 0.02, 0.58, 0.86)


def cab_inside(p):
    """Floor, dash, wheel, two seats and a crew bench, and the diesel under a hatch between the front seats."""
    y0 = CAB_Y0
    screen = ((y0 + 0.02, BELT + 0.005), (y0 + 0.2, TOP - 0.008))
    house = 0.34
    for a, b, x0, x1 in ((y0 + 0.02, -4.20, -HW + 0.06, HW - 0.06), (-3.20, CAB_Y1 - 0.04, -HW + 0.06, HW - 0.06),
                         (-4.20, -3.20, -HW + 0.06, -house), (-4.20, -3.20, house, HW - 0.06)):
        fv.span(p, fv.FLOOR, x0, x1, a, b, FLOOR - 0.035, FLOOR)
    hip = FLOOR + fv.SEAT_DROP
    x = 0.74
    with fv.tag(p, fv.CABIN_TAG):
        fv.dashboard(p, HW - 0.12, y0 + 0.04, y0 + 0.22, hip, -x, screen)
        fv.steering_wheel(p, (x, y0 + 0.36, hip + 0.34), 0.23, (x, y0 + 0.23, hip + 0.22))
        fv.pedals(p, x, y0 + 0.06, FLOOR)
        for s in (-1, 1):
            fv.bucket_seat(p, (s * x, -3.75, hip), FLOOR, 0.58, 0.92, width=0.56)
        hips = [(-0.6, -2.42, hip), (0.0, -2.42, hip), (0.6, -2.42, hip)]
        fv.bench_seat(p, hips, FLOOR, 0.55, 0.85, 0.92, base_from=-0.18)
    for n, at in enumerate([(x, -3.75, hip), (-x, -3.75, hip)] + hips, 1):
        fv.seat_mark(p, n, at)
    for s in (-1, 1):                                                                  # the doghouse round the engine
        fv.span(p, fv.DARK, s * (house - 0.025), s * house, -4.2, -3.2, 0.68, 1.46)
    for a, b in ((-4.22, -4.19), (-3.21, -3.18)):
        fv.span(p, fv.DARK, -house + 0.001, house - 0.001, a, b, 0.68, 1.459)
    fv.span(p, fv.DARK, -house + 0.01, house - 0.01, -4.19, -3.21, 0.66, 0.69)
    with fv.tag(p, fv.ENGINE):
        engines.place(p, engines.DIESEL, (0.0, -3.72, 0.66), scale=(0.82, 1.05, 0.95))
    pivot = (0.0, -3.17, 1.49)
    for s in (-1, 1):
        fv.hinge_bracket(p, s * 0.296, s * 0.32, pivot, top=0.015)
    with p.part("Hood", pivot=pivot, kind=fv.HINGE, axis="x", limit=-70.0):
        fv.hinge(p, "Hood", "x", pivot, fv.LID_R, 2 * house - 0.14, (-0.18, 0.18), RED, sides=6)
        fv.span(p, fv.DARK, -house, house, -4.24, -3.175, 1.462, 1.515)
        fv.span(p, fv.TRIM, -0.1, 0.1, -4.19, -4.14, 1.51, 1.54)


def pump_panel(p):
    """The midship station: a steel house with gauges over intake and discharge outlets, each with a cap on a chain."""
    y0, y1 = -1.92, -0.82
    fv.span(p, fv.TRIM, -HW + 0.03, HW - 0.03, y0, y1, 0.70, 2.32)
    for s in (-1, 1):
        fv.span(p, fv.DARK, s * (HW - 0.031), s * (HW - 0.022), y0 + 0.05, y1 - 0.05, 1.52, 2.24)
        for k in range(8):
            y, z = y0 + 0.2 + (k % 4) * 0.235, 2.08 - (k // 4) * 0.22
            fv.disc(p, fv.TRIM, "x", (s * (HW + 0.004), y, z), 0.082, 8, s, deep=0.028)
            fv.disc(p, "label_white", "x", (s * (HW + 0.0055), y, z), 0.066, 8, s)
            a, b, c = ((s * (HW + 0.008), y, z - 0.005), (s * (HW + 0.008), y + 0.045, z + 0.038), (s * (HW + 0.008), y, z + 0.007))
            p.poly(fv.RED, [a, b, c], facing=(s, 0, 0))                                   # the needle, its tail down on the dial
            p.poly(fv.RED, [a, c, (s * (HW + 0.0055), y - 0.022, z)], facing=(s, 0, 0))
        for k in range(5):
            y = y0 + 0.17 + k * 0.19
            p.cyl(("cloth_red", "truck_blue", "food_orange", "paint_yellow", "label_white")[k], (s * (HW + 0.01), y, 1.62), 0.035,
                  0.09, n=8, axis="x")
        for y, z, r in ((y0 + 0.3, 1.18, 0.14), (y0 + 0.72, 1.18, 0.095), (y0 + 0.93, 1.18, 0.095), (y0 + 0.3, 0.84, 0.08),
                        (y0 + 0.62, 0.84, 0.08)):
            p.cyl(fv.DARK, (s * (HW + 0.005), y, z), r, 0.07, n=10, axis="x")
            p.cyl(BRASS, (s * (HW + 0.055), y, z), r * 0.82, 0.05, n=10, axis="x")
            fv.disc(p, fv.BLK, "x", (s * (HW + 0.081), y, z), r * 0.3, 8, s)
            fv._rod(p, fv.DARK, (s * (HW + 0.07), y, z + r * 0.8), (s * (HW - 0.02), y + r, z + r * 0.9), 0.012)
        fv.span(p, fv.TRIM, s * (HW - 0.06), s * (HW + 0.16), y0, y1, 0.645, 0.705)                  # the operator's step
    fv.span(p, fv.DARK, -HW + 0.1, HW - 0.1, y0 + 0.1, y1 - 0.1, 2.318, 2.36)


BODY = (-0.78, 4.45, 2.25, 1.20, 0.52)          # front, back, top, where the lockers' wall starts, their depth


def _side(p, s, side, lockers, first):
    """One side of the body: skirt, locker wall and its lockers, numbered after `first`."""
    y0, y1, top, split, deep = BODY
    low = [(a, b) for a, b, c, _ in lockers if c < split]
    cuts = [y0] + [v for hole in low for v in hole] + [y1]
    for a, b in zip(cuts[::2], cuts[1::2]):
        rp.skirt(p, s, HW, a, b, 0.66, split, RED, [(REAR_Y, R)] if a < REAR_Y < b else [])
    for a, b, c, _ in lockers:
        if c < split:
            fv.span(p, RED, s * (HW - rp.WALL), s * HW, a, b, 0.66, c)
    rp.wall(p, s, HW, y0, y1, split, top, RED, lockers, STRIPE)
    for k, (a, b, c, d) in enumerate(lockers, 1):
        rp.compartment(p, f"Locker_{side}{k}", s, HW, a, b, c, d, RED, f"Cargo_{first + k}", STRIPE, depth=deep)
    rp.arch_trim(p, s, HW, HW - 0.75, REAR_Y, R, 0.66)
    fv.span(p, fv.TRIM, s * (HW - deep - 0.03), s * (HW + 0.004), y0 - 0.005, y1, top - 0.002, top + 0.03)   # tread plate caps


def _hose_bed(p, y0, y1):
    for k in range(5):
        x = -0.54 + k * 0.27
        colour = "linen" if k % 2 == 0 else "hay"
        for j, z in enumerate((1.56, 1.76)):
            fv.span(p, colour, x - 0.115, x + 0.115, y0 + 0.14 + 0.05 * j, y1 - 0.12 - 0.04 * ((j + k) % 3), z, z + 0.2 - 0.05 * j)
        fv.span(p, fv.TRIM, x - 0.05, x + 0.05, y1 - 0.2, y1 - 0.07, 1.89, 1.96)                                  # couplings


def _ladders_and_hoses(p, y1, top):
    """The ground ladders, the suction hoses and the grab rails."""
    # two ground ladders on the kerb side, in brackets
    for dx, z0, z1 in ((0.04, 2.34, 2.74), (0.17, 2.34, 2.70)):
        x = -(HW - 0.2 - dx)
        for z in (z0, z1):
            fv.span(p, fv.TRIM, x - 0.03, x + 0.03, -0.55, 4.25, z, z + 0.055)
        for i in range(13):
            y = -0.38 + i * 0.37
            fv.span(p, fv.TRIM, x - 0.014, x + 0.014, y, y + 0.035, z0 + 0.05, z1 + 0.002)
    for y in (0.2, 3.6):
        fv.span(p, fv.DARK, -HW + 0.03, -HW + 0.42, y, y + 0.07, top + 0.025, 2.345)
    # hard suction hoses on the driver's side
    for x, z in ((HW - 0.16, 2.37), (HW - 0.36, 2.37)):
        fv._barrel(p, fv.TYRE, (x, 1.7, z), 0.09, 4.2, "y", n=10)
        for y in (-0.45, 3.85):
            fv._barrel(p, BRASS, (x, y, z), 0.105, 0.14, "y", n=10)
        for y in (0.3, 1.7, 3.1):
            fv.span(p, fv.DARK, x - 0.11, x + 0.11, y, y + 0.06, top + 0.028, z - 0.06)
    for s in (-1, 1):                                                                   # grab rails at the tail
        fv._rod(p, fv.TRIM, (s * (HW - 0.06), y1 + 0.05, 1.1), (s * (HW - 0.06), y1 + 0.05, 2.1), 0.035)
        for z in (1.12, 2.08):
            fv._rod(p, fv.TRIM, (s * (HW - 0.06), y1 - 0.02, z), (s * (HW - 0.06), y1 + 0.06, z), 0.03)


def body(p):
    """Lockers down both sides, the hose bed between them, ladders, suction hoses and the rear step."""
    y0, y1, top, _, deep = BODY
    lockers = [(-0.68, 0.45, 0.78, 2.14), (0.55, 1.72, 0.78, 2.14), (1.84, 3.06, 1.36, 2.14), (3.18, 4.35, 0.78, 2.14)]
    for s, side, first in ((1, "L", 0), (-1, "R", len(lockers))):
        _side(p, s, side, lockers, first)
    inner = HW - deep
    fv.span(p, RED, -inner - 0.02, inner + 0.02, y0, y0 + 0.05, 0.9, 2.25)
    fv.span(p, fv.DARK, -inner - 0.01, inner + 0.01, y0 + 0.04, y1 - 0.01, 1.50, 1.56)                           # the hose bed's floor
    _hose_bed(p, y0, y1)
    fv.span(p, RED, -inner - 0.02, inner + 0.02, y1 - 0.05, y1 - 0.002, 0.70, 1.56)                              # the tail
    for s in (-1, 1):
        fv.span(p, RED, s * inner, s * HW, y1 - 0.05, y1 - 0.001, 0.66, top)
    fv.span(p, fv.TRIM, -inner - 0.01, inner + 0.01, y1 - 0.07, y1 - 0.01, 2.04, 2.12)                           # bar over the bed
    _ladders_and_hoses(p, y1, top)
    rp.rear_step(p, HW, y1, y1 - 0.1, 0.46, 0.66, deep=0.42)


def running_gear(p):
    rp.wheels(p, [(FRONT_Y, R, HW), (REAR_Y, R, HW)], 0.34, dual=(1,))
    rp.frame_rails(p, CAB_Y0 + 0.2, 4.35, 0.46, 0.64, half=0.46)
    for y in (-3.6, -2.4):
        fv.span(p, fv.DARK, -0.6, 0.6, y - 0.06, y + 0.06, 0.62, 0.67)
    fv.span(p, fv.DARK, -0.5, 0.5, -1.93, -0.8, 0.62, 0.705)
    fv.span(p, fv.DARK, -0.5, 0.5, -2.02, -1.9, 0.6, 1.1)
    for y in (-0.4, 1.0, 3.4):
        fv.span(p, fv.DARK, -0.75, 0.75, y - 0.06, y + 0.06, 0.62, 0.665)
    rp.tank(p, 1, HW - 0.3, -1.9, -0.9, 0.44, 0.19, frame_x=0.44)
    fv.span(p, fv.DARK, -HW + 0.1, -0.44, -1.9, -1.1, 0.30, 0.60)                      # batteries
    fv.driveline(p, -2.9, 2.0, REAR_Y, 0.46, R)
    fv.exhaust_run(p, (-0.3, -3.3, 0.7), 0.42, 1.6, -0.8)


def lamps(p):
    fv.span(p, fv.DARK, -HW + 0.12, HW - 0.12, -4.14, -3.9, TOP + 0.155, TOP + 0.21)   # the roof bar
    for x, role in ((-0.92, "main"), (-0.46, "main"), (0.0, "front_centre"), (0.46, "main"), (0.92, "main")):
        rp.lamp_box(p, role, (x, -4.02, TOP + 0.265), (0.3, 0.22, 0.11))
    for s in (-1, 1):
        rp.lamp_box(p, "main", (s * 0.95, CAB_Y0 - 0.022, 1.73), (0.2, 0.04, 0.1))
        rp.lamp_box(p, "main", (s * (HW + 0.012), CAB_Y0 + 0.07, 1.2), (0.04, 0.1, 0.16))
        rp.lamp_box(p, "main", (s * (HW + 0.012), -3.53, 2.0), (0.04, 0.11, 0.16))
        rp.lamp_box(p, "main", (s * (HW - 0.17), 4.47, 2.1), (0.2, 0.045, 0.2), rear=True)
        rp.lamp_box(p, "main", (s * (HW - 0.17), 4.47, 0.95), (0.2, 0.045, 0.14), rear=True)
        rp.lamp_box(p, "main", (s * (HW + 0.012), 4.40, 0.98), (0.04, 0.08, 0.14))
    rp.lamp_box(p, "rear_centre", (0.0, 4.46, 2.08), (0.32, 0.045, 0.13), rear=True)


def lettering(p):
    """FIRE on both sides of the raised roof."""
    for s, face in ((1, "+x"), (-1, "-x")):
        rp.panel(p, RED, face, s * (HW - 0.012), -3.15, -2.25, 2.73, 2.92, deep=0.015, text=rp.US["words"]["fire"], ink=INK,
                 h=0.15, foot=2.75)


def pumper(name="GV_Fire_Pumper_01"):
    p = props_lib.Prop(name)
    running_gear(p)
    cab_shell(p)
    cab_inside(p)
    pump_panel(p)
    body(p)
    lamps(p)
    lettering(p)
    return p


BUILDERS = {"GV_Fire_Pumper_01": pumper}
