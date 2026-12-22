"""The four-door sedans: the family car, the taxi, the sheriff's car and the wreck, on one body with their own faces, fittings and colours.

Sized to the shared people in the drive_pose "Drive" and "Ride" layouts: floor at 0.20 m, hip point 0.30 above it, headroom above the head.
Parts and origins as in fresh_vehicles; Seat_1 driver (-X), Seat_2 front passenger, Seat_3 and Seat_5 the adults on the rear bench, Seat_4 the
middle place, which is a child's.
"""

import math

import engines
import props_lib
from fresh_vehicles import (AMBER, BLK, BLUE, CABIN, CABIN_TAG, CARGO, CARGO_1, CEILING, CUSHION, DARK, DOOR_R, ENGINE, FACTS, FLOOR, FRONT_DOOR, GAP,
                            GLASS, HINGE, LAMP, LID_R, RED, TRIM, TYRE, V, WHITE, _hood_cowl, _rod, arch_lip, bench_seat, bucket_seat, bumper,
                            crease, dashboard, door, engine_bay, exhaust_run, grille, hexa, hinge, interp, mark, pane, pedals, prism, seat_mark,
                            shoulder, side_body, slope, span, steering_wheel, tag, wheel, wheel_liner)
import common

FLOOR_Z = 0.20
HIP = FLOOR_Z + 0.30
FRONT_X, REAR_X = 0.43, 0.47
F_DOOR, R_DOOR = -0.824, 0.30                     # y of the front and rear doors' hinges
ARCH_R = 0.41


class Sedan:
    """One sedan: the shared body; the variants change the class attributes and the face, tail and fittings methods."""
    body = "truck_blue"
    door_colour = None               # None: as the body
    roof_colour = None
    hw = 0.915
    ceiling = 1.478
    roof_top = 1.505
    front_hip, rear_hip = -0.17, 0.75
    wheel_r, wheel_w = 0.33, 0.24
    hub = TRIM
    crease_colour = None
    belt = [(-2.40, 0.86), (-2.05, 0.93), (-0.95, 0.99), (1.53, 0.99), (2.25, 0.98), (2.40, 0.92)]

    def __init__(self, name):
        self.name = name
        self.p = props_lib.Prop(name)

    def build(self):
        p = self.p
        self.wheels()
        for s in (-1, 1):
            self.side(s)
        self.front()
        self.engine()
        self.cabin()
        self.trunk()
        self.glasshouse()
        self.fittings()
        FACTS[self.name][CEILING] = self.ceiling
        return p

    # ---- wheels ------------------------------------------------------------------------------------------------------------
    def wheels(self):
        p, r, w = self.p, self.wheel_r, self.wheel_w
        for s, side in ((1, "L"), (-1, "R")):
            wheel(p, f"Wheel_F{side}", s * 0.82, -1.35, r, w, hub=self.hub)
            wheel(p, f"Wheel_R{side}", s * 0.82, 1.35, r, w, hub=self.hub)
            wheel_liner(p, s * 0.648, s * (self.hw - 0.05), -1.35, r, ARCH_R, 0.20)
            wheel_liner(p, s * 0.648, s * (self.hw - 0.05), 1.35, r, ARCH_R, 0.20)
        for y in (-1.35, 1.35):
            p.cyl(BLK, (0, y, r), 0.045, 2 * 0.82 - w * 0.5, n=6, axis="x")

    # ---- sides and doors ---------------------------------------------------------------------------------------------------
    def side(self, s):
        p, hw, belt, body = self.p, self.hw, self.belt, self.body
        side = "L" if s > 0 else "R"
        r = self.wheel_r
        side_body(p, body, s * hw, -2.40, -1.765, 0.36, belt)
        side_body(p, body, s * hw, -1.765, F_DOOR - DOOR_R - GAP, 0.23, belt, arch=(-1.35, r, ARCH_R))
        side_body(p, body, s * hw, 0.93, 1.765, 0.23, belt, arch=(1.35, r, ARCH_R))
        side_body(p, body, s * hw, 1.765, 2.40, 0.36, belt)
        for y in (-1.35, 1.35):
            arch_lip(p, s * hw, y, r, ARCH_R, 0.24)
        span(p, BLK, s * 0.80, s * (hw - 0.012), -0.93, 0.93, 0.18, 0.229)
        for ya, yb in ((-2.385, -1.765), (-1.765, F_DOOR - DOOR_R - GAP), (0.93, 1.765), (1.765, 2.385)):
            crease(p, self.crease_colour or body, s, hw, shoulder(belt, ya, yb))
        self.doors(s, side)
        self.pillars(s)

    def doors(self, s, side):
        p, hw, belt = self.p, self.hw, self.belt
        colour = self.door_colour or self.body
        top = self.ceiling - 0.04
        x_low, x_high = hw - 0.025, hw - 0.145
        b_front = R_DOOR - DOOR_R - GAP - 0.035
        door(p, f"{FRONT_DOOR}{side}", s, colour, (s * (hw - DOOR_R), F_DOOR, 0.63), [(F_DOOR, 0.235), (b_front, 0.235)], belt,
             (x_low, x_high, top, (-0.78, -0.47, b_front - 0.05, b_front - 0.05)), mirror_at=(self.body, hw - 0.01, -0.74, 0.995),
             extra=self.door_paint(True))
        door(p, f"Door_R{side}", s, colour, (s * (hw - DOOR_R), R_DOOR, 0.63), [(R_DOOR, 0.235), (0.925, 0.235)], belt,
             (x_low, x_high, top, (0.36, 0.36, 0.98, 1.13)), extra=self.door_paint(False))

    def door_paint(self, front):
        """What goes on a door: the shoulder line."""
        def paint(p, s, x_out, y0, y1):
            crease(p, self.crease_colour or self.door_colour or self.body, s, abs(x_out), shoulder(self.belt, y0 + 0.02, y1 - 0.02))
        return paint

    def pillars(self, s):
        p, hw, body = self.p, self.hw, self.body
        top = self.ceiling
        _rod(p, body, (s * (hw - 0.035), -0.93, 0.985), (s * (hw - 0.17), -0.50, top - 0.005), 0.065)
        b = R_DOOR - DOOR_R - GAP - 0.03
        side_body(p, body, s * hw, b, b + 0.03, 0.23, self.belt)
        _rod(p, BLK, (s * (hw - 0.16), b + 0.015, 0.24), (s * (hw - 0.16), b + 0.015, 0.99), 0.05)
        _rod(p, BLK, (s * (hw - 0.155), b + 0.015, 0.98), (s * (hw - 0.19), b + 0.015, top - 0.005), 0.05)
        post = [(hw - 0.04, 0.94, 0.985), (hw - 0.02, 1.54, 0.985), (hw - 0.17, 1.19, top), (hw - 0.17, 1.02, top)]
        hexa(p, body, [(s * x, y, z) for x, y, z in post], [(s * (x - 0.045), y, z) for x, y, z in post])

    # ---- nose --------------------------------------------------------------------------------------------------------------
    def front(self):
        p, hw, belt, body = self.p, self.hw, self.belt, self.body
        for s in (-1, 1):
            for ya, yb in ((-2.394, -2.05), (-2.05, -0.955)):
                slope(p, body, s * 0.66, s * (hw - 0.035), (ya, interp(belt, ya) - 0.002), (yb, interp(belt, yb) - 0.002), 0.035)
        _hood_cowl(p, body, -0.975, interp(belt, -0.975), 0.652)
        self.hood()
        span(p, body, -hw + 0.061, hw - 0.061, -2.40, -2.345, 0.40, interp(belt, -2.40) - 0.032)
        self.face()

    def hood(self):
        p, belt, body = self.p, self.belt, self.body
        pivot = (0, -0.975, interp(belt, -0.975) - LID_R)
        with p.part("Hood", pivot=pivot, kind=HINGE, axis="x", limit=-60.0):
            hinge(p, "Hood", "x", pivot, LID_R, 1.30, (-0.45, 0.45), body)
            for ya, yb in ((-2.40, -2.05), (-2.05, -0.975)):
                self.hood_leaf((ya, interp(belt, ya)), (yb, interp(belt, yb)), 0.022 if yb < -1.5 else 0.0)

    def hood_leaf(self, a, b, rise):
        for s in (-1, 1):
            hexa(self.p, self.body,
                 [(0.0, a[0], a[1] + 0.022), (s * 0.652, a[0], a[1]), (s * 0.652, a[0], a[1] - 0.028), (0.0, a[0], a[1] - 0.006)],
                 [(0.0, b[0], b[1] + rise), (s * 0.652, b[0], b[1]), (s * 0.652, b[0], b[1] - 0.028), (0.0, b[0], b[1] - 0.006)])

    def face(self):
        """Two-bar chrome grille, a lamp each side, an amber marker outboard."""
        p, hw = self.p, self.hw
        grille(p, 0.32, -2.405, 0.55, 0.75, bars=3)
        for s in (-1, 1):
            span(p, TRIM, s * 0.40, s * 0.75, -2.406, -2.38, 0.615, 0.745)
            span(p, LAMP, s * 0.42, s * 0.73, -2.418, -2.404, 0.635, 0.725)
            span(p, AMBER, s * 0.76, s * 0.83, -2.41, -2.38, 0.635, 0.725)
        bumper(p, hw + 0.012, -2.395, -1, 0.37, 0.50)
        span(p, BLK, -0.80, 0.80, -2.38, -2.33, 0.28, 0.42)

    # ---- engine bay ----------------------------------------------------------------------------------------------------------
    def engine(self):
        p, belt = self.p, self.belt
        engine_bay(p, self.body, 0.645, -2.33, -1.135, 0.22, belt)
        span(p, DARK, -0.66, 0.66, -1.115, -0.955, 0.905, 0.93)
        at = (0.02, -1.52, 0.27)
        with tag(p, ENGINE):
            engines.place(p, "inline_four", at, turn=True)
            engines.radiator(p, (0, -2.19, 0.218), 0.80, 0.48)
            engines.battery(p, (-0.50, -1.95, 0.45))
            span(p, DARK, -0.644, -0.37, -2.08, -1.82, 0.42, 0.452)
            engines.hose(p, [(0.22, -2.17, 0.66), (0.30, -1.90, 0.66), (0.28, -1.66, 0.60)])
            span(p, BLUE, 0.45, 0.646, -1.30, -1.15, 0.55, 0.72)
            p.cyl(LAMP, (0.535, -1.23, 0.735), 0.03, 0.03, n=8)
        exhaust_run(p, engines.outlet("inline_four", at, turn=True), 0.16, 2.34, 0.33)

    # ---- cabin -------------------------------------------------------------------------------------------------------------
    def screen(self):
        return (-0.95, 0.985), (-0.52, self.ceiling - 0.008)

    def cabin(self):
        p, hw = self.p, self.hw
        span(p, FLOOR, -hw + 0.075, hw - 0.075, -1.135, 1.17, FLOOR_Z - 0.02, FLOOR_Z)
        front, rear = self.front_hip, self.rear_hip
        with tag(p, CABIN_TAG):
            dashboard(p, hw - 0.095, -0.95, -0.78, HIP, FRONT_X, self.screen())
            steering_wheel(p, (-FRONT_X, -0.57, HIP + 0.31), 0.165, (-FRONT_X, -0.76, HIP + 0.21))
            pedals(p, -FRONT_X, -1.13, FLOOR_Z)
            for s in (-1, 1):
                bucket_seat(p, (s * FRONT_X, front, HIP), FLOOR_Z, 0.42, 0.70)
            seats = [(k * REAR_X, rear, HIP) for k in (-1, 0, 1)]
            bench_seat(p, seats, FLOOR_Z, 0.42, 0.70, 0.74, base_from=-0.19)
            span(p, CABIN, -0.055, 0.055, -0.62, 0.02, FLOOR_Z - 0.002, HIP - 0.09)
            _rod(p, BLK, (0, -0.44, HIP - 0.10), (0, -0.48, HIP + 0.02), 0.03)
        for n, hip in enumerate([(-FRONT_X, front, HIP), (FRONT_X, front, HIP)] + seats, 1):
            seat_mark(p, n, hip)

    # ---- tail --------------------------------------------------------------------------------------------------------------
    def trunk(self):
        p, hw, belt, body = self.p, self.hw, self.belt, self.body
        span(p, CABIN, -0.83, 0.83, 1.17, 1.20, 0.182, 0.93)
        span(p, CABIN, -0.79, 0.79, 1.185, 1.52, 0.93, 0.95)
        span(p, DARK, -0.84, 0.84, 1.20, 2.33, 0.385, 0.42)
        for s in (-1, 1):
            span(p, DARK, s * 0.648, s * 0.86, 1.20, 1.78, 0.42, 0.775)
            for ya, yb in ((1.53, 2.25), (2.25, 2.394)):
                slope(p, body, s * 0.80, s * (hw - 0.035), (ya, interp(belt, ya) - 0.002), (yb, interp(belt, yb) - 0.002), 0.035)
        z = interp(belt, 1.53) - LID_R
        span(p, body, -0.81, 0.81, 1.53 - LID_R - GAP - 0.028, 1.53 - LID_R - GAP, z - 0.022, z + 0.008)
        with p.part("Trunk", pivot=(0, 1.53, z), kind=HINGE, axis="x", limit=60.0):
            hinge(p, "Trunk", "x", (0, 1.53, z), LID_R, 1.58, (-0.55, 0.55), body)
            for ya, yb in ((1.53, 2.25), (2.25, 2.405)):
                slope(p, body, -0.792, 0.792, (ya, interp(belt, ya)), (yb, interp(belt, yb)), 0.028)
            span(p, body, -0.76, 0.76, 2.372, 2.40, 0.745, 0.905)
            span(p, TRIM, -0.12, 0.12, 2.398, 2.41, 0.82, 0.85)
        span(p, body, -hw + 0.061, hw - 0.061, 2.345, 2.40, 0.40, 0.737)
        self.tail()
        mark(p, CARGO, CARGO_1, (0, 1.76, 0.42), (1.26, 1.05, 0.50))

    def tail(self):
        p, hw = self.p, self.hw
        bumper(p, hw + 0.012, 2.395, 1, 0.37, 0.50)
        span(p, BLK, -0.80, 0.80, 2.30, 2.37, 0.30, 0.42)
        span(p, WHITE, -0.2, 0.2, 2.396, 2.412, 0.52, 0.68)
        self.tail_lamps()

    def tail_lamps(self):
        for s in (-1, 1):
            span(self.p, BLK, s * 0.50, s * 0.86, 2.39, 2.412, 0.57, 0.73)
            span(self.p, RED, s * 0.52, s * 0.84, 2.40, 2.425, 0.59, 0.71)

    # ---- glass and roof ----------------------------------------------------------------------------------------------------
    def glasshouse(self):
        p, hw, top = self.p, self.hw, self.ceiling
        roof = self.roof_colour or self.body
        pane(p, hw - 0.04, hw - 0.19, *self.screen(), -1)
        pane(p, hw - 0.05, hw - 0.20, (1.515, 0.99), (1.175, top - 0.004), 1)
        x0, x1 = hw - 0.14, hw - 0.20
        with tag(p, "roof"):
            hexa(p, roof, [(-x0, -0.53, top), (x0, -0.53, top), (x0, 1.19, top), (-x0, 1.19, top)],
                 [(-x1, -0.44, self.roof_top), (x1, -0.44, self.roof_top), (x1, 1.10, self.roof_top), (-x1, 1.10, self.roof_top)])
        span(p, BLK, -0.14, 0.14, -0.48, -0.44, top - 0.06, top - 0.001)

    def fittings(self):
        """Whatever the variant adds."""


class Taxi(Sedan):
    """A yellow cab: tall roof, upright chrome face with round twin lamps, roof sign, checker band, fare meter, chrome wheels."""
    body = "paint_yellow"
    ceiling = 1.49
    roof_top = 1.52
    belt = [(-2.40, 0.89), (-2.05, 0.94), (-0.95, 0.99), (1.53, 0.99), (2.25, 0.98), (2.40, 0.95)]
    crease_colour = BLK

    def face(self):
        p, hw = self.p, self.hw
        span(p, TRIM, -0.36, 0.36, -2.415, -2.39, 0.53, 0.80)
        for k in range(9):
            x = -0.30 + 0.075 * k
            span(p, BLK, x - 0.02, x + 0.02, -2.424, -2.412, 0.555, 0.775)
        for s in (-1, 1):
            for x in (0.49, 0.69):
                p.cyl(TRIM, (s * x, -2.40, 0.68), 0.092, 0.03, n=10, axis="y")
                p.cyl(WHITE, (s * x, -2.42, 0.68), 0.068, 0.02, n=10, axis="y")
            span(p, AMBER, s * 0.45, s * 0.73, -2.41, -2.39, 0.52, 0.56)
        bumper(p, hw + 0.03, -2.395, -1, 0.36, 0.50)
        for s in (-1, 1):
            span(p, TRIM, s * 0.34, s * 0.42, -2.50, -2.46, 0.37, 0.55)
        span(p, BLK, -0.80, 0.80, -2.38, -2.33, 0.28, 0.42)

    def checker(self, s, x_out, y0, y1):
        """A band of black and white squares, two rows, on a side from y0 to y1."""
        n = max(1, round((y1 - y0) / 0.09))
        step = (y1 - y0) / n
        for k in range(n):
            for row, z in enumerate((0.66, 0.72)):
                col = BLK if (k + row) % 2 else WHITE
                span(self.p, col, s * (x_out - 0.004), s * (x_out + 0.006), y0 + k * step, y0 + (k + 1) * step, z, z + 0.06)

    def door_paint(self, front):
        base = super().door_paint(front)

        def paint(p, s, x_out, y0, y1):
            base(p, s, x_out, y0, y1)
            self.checker(s, abs(x_out), y0 + 0.02, y1 - 0.02)
        return paint

    def side(self, s):
        super().side(s)
        self.checker(s, self.hw, -0.92, F_DOOR - DOOR_R - GAP - 0.005)
        self.checker(s, self.hw, 1.77, 2.37)

    def fittings(self):
        p, top = self.p, self.roof_top
        for y in (0.18, 0.38):
            span(p, TRIM, -0.24, 0.24, y - 0.02, y + 0.02, top - 0.002, top + 0.03)
        hexa(p, LAMP, [(-0.34, 0.14, top + 0.03), (0.34, 0.14, top + 0.03), (0.34, 0.42, top + 0.03), (-0.34, 0.42, top + 0.03)],
             [(-0.27, 0.20, top + 0.20), (0.27, 0.20, top + 0.20), (0.27, 0.36, top + 0.20), (-0.27, 0.36, top + 0.20)])
        span(p, BLK, -0.29, 0.29, 0.135, 0.425, top + 0.06, top + 0.085)
        span(p, BLK, -0.28, 0.28, 0.19, 0.37, top + 0.198, top + 0.215)
        span(p, BLK, -0.09, 0.09, -0.795, -0.70, 0.86, 0.95)
        span(p, AMBER, -0.06, 0.06, -0.702, -0.694, 0.89, 0.93)
        span(p, WHITE, 0.03, 0.06, -0.73, -0.70, 0.948, 0.962)


class Police(Sedan):
    """A sheriff's cruiser: black with white doors and roof, a plain star, push bar, light bar, spotlight, a partition, a radio and heavy wheels."""
    body = BLK
    door_colour = WHITE
    roof_colour = WHITE
    hw = 0.925
    ceiling = 1.555
    roof_top = 1.585
    front_hip, rear_hip = -0.18, 0.77
    wheel_r, wheel_w = 0.345, 0.28
    hub = DARK
    crease_colour = None
    belt = [(-2.40, 0.87), (-2.05, 0.94), (-0.95, 0.99), (1.53, 0.99), (2.25, 0.99), (2.40, 0.93)]

    def wheels(self):
        super().wheels()

    def door_paint(self, front):
        base = super().door_paint(front)

        def paint(p, s, x_out, y0, y1):
            base(p, s, x_out, y0, y1)
            if front:
                self.star(s, abs(x_out), (y0 + y1) / 2 - 0.04, 0.60)
        return paint

    def star(self, s, x, y, z):
        """A plain five-pointed star in tan and dark, flat on the door."""
        for r, proud, col in ((0.175, 0.006, DARK), (0.140, 0.011, "tan_uniform")):
            pts = [(y + (r if k % 2 == 0 else r * 0.45) * math.sin(math.radians(36 * k)),
                    z + (r if k % 2 == 0 else r * 0.45) * math.cos(math.radians(36 * k))) for k in range(10)]
            for k in range(0, 10, 2):
                tri = [pts[k], pts[(k + 1) % 10], (y, z), pts[(k - 1) % 10]]
                prism(self.p, col, tri, s * (x - 0.004), s * (x + proud))

    def face(self):
        p, hw = self.p, self.hw
        span(p, BLK, -0.42, 0.42, -2.41, -2.39, 0.56, 0.76)
        for z in (0.60, 0.66, 0.72):
            span(p, DARK, -0.40, 0.40, -2.42, -2.406, z - 0.012, z + 0.012)
        for s in (-1, 1):
            span(p, TRIM, s * 0.45, s * 0.83, -2.408, -2.385, 0.62, 0.77)
            for x0, x1 in ((0.47, 0.63), (0.65, 0.81)):
                span(p, LAMP, s * x0, s * x1, -2.42, -2.404, 0.64, 0.75)
        bumper(p, hw + 0.015, -2.395, -1, 0.36, 0.50)
        self.push_bar()
        span(p, BLK, -0.80, 0.80, -2.38, -2.33, 0.28, 0.42)

    def push_bar(self):
        p = self.p
        for s in (-1, 1):
            span(p, DARK, s * 0.30, s * 0.38, -2.56, -2.50, 0.30, 0.84)
            span(p, DARK, s * 0.31, s * 0.37, -2.52, -2.43, 0.40, 0.45)
            span(p, BLK, s * 0.295, s * 0.385, -2.58, -2.55, 0.52, 0.80)
        for z in (0.52, 0.78):
            span(p, DARK, -0.62, 0.62, -2.575, -2.535, z - 0.025, z + 0.025)

    def tail_lamps(self):
        p = self.p
        for s in (-1, 1):
            span(p, TRIM, s * 0.44, s * 0.87, 2.39, 2.41, 0.60, 0.76)
            span(p, RED, s * 0.55, s * 0.86, 2.40, 2.425, 0.62, 0.74)
            span(p, WHITE, s * 0.45, s * 0.53, 2.40, 2.42, 0.62, 0.74)

    def fittings(self):
        self.light_bar()
        self.spotlight()
        self.partition()
        self.radio()

    def light_bar(self):
        p, top = self.p, self.roof_top
        for x in (-0.48, 0.48):
            span(p, DARK, x - 0.05, x + 0.05, 0.14, 0.34, top - 0.002, top + 0.03)
        span(p, BLK, -0.68, 0.68, 0.12, 0.36, top + 0.028, top + 0.055)
        for s, col in ((-1, RED), (1, "tile_blue")):
            span(p, col, s * 0.16, s * 0.66, 0.14, 0.34, top + 0.055, top + 0.14)
        span(p, TRIM, -0.155, 0.155, 0.15, 0.33, top + 0.055, top + 0.12)

    def spotlight(self):
        p = self.p
        _rod(p, DARK, (-0.86, -0.85, 1.05), (-0.99, -0.86, 1.13), 0.03)
        p.cyl(TRIM, (-1.02, -0.87, 1.15), 0.07, 0.11, n=10, axis="y")
        p.cyl(WHITE, (-1.02, -0.93, 1.15), 0.055, 0.015, n=10, axis="y")

    def partition(self):
        """A cage between the front seats and the back: a solid lower panel, a frame and bars with see-through above."""
        p, x = self.p, self.hw - 0.17
        y = 0.275
        span(p, DARK, -x, x, y, y + 0.02, FLOOR_Z - 0.002, 0.88)
        span(p, DARK, -x, x, y, y + 0.02, 1.38, 1.42)
        for k in range(-7, 8):
            _rod(p, DARK, (k * x / 7.3, y + 0.01, 0.87), (k * x / 7.3, y + 0.01, 1.39), 0.016)
        for z in (1.02, 1.22):
            _rod(p, DARK, (-x, y + 0.01, z), (x, y + 0.01, z), 0.016)

    def radio(self):
        p = self.p
        span(p, DARK, -0.12, 0.12, -0.80, -0.70, 0.60, 0.72)
        for x in (-0.07, 0.0):
            p.cyl(TRIM, (x, -0.70, 0.66), 0.018, 0.015, n=6, axis="y")
        span(p, AMBER, 0.03, 0.10, -0.702, -0.694, 0.64, 0.685)
        span(p, BLK, 0.13, 0.17, -0.77, -0.71, 0.62, 0.70)
        for k in range(8):
            a, b = (math.radians(70 * i) for i in (k, k + 1))
            _rod(p, BLK, (0.15 + 0.012 * math.cos(a), -0.72 + 0.012 * math.sin(a), 0.62 - 0.012 * k),
                 (0.15 + 0.012 * math.cos(b), -0.72 + 0.012 * math.sin(b), 0.62 - 0.012 * (k + 1)), 0.008)
        _rod(p, DARK, (0, -0.55, HIP - 0.10), (0, -0.50, 0.73), 0.035)
        span(p, BLK, -0.13, 0.13, -0.50, -0.47, 0.72, 0.89)
        span(p, "screen", -0.11, 0.11, -0.471, -0.466, 0.74, 0.87)


def sedan(name="GV_Sedan_01"):
    return Sedan(name).build()


def taxi(name="GV_Taxi_Yellow_01"):
    return Taxi(name).build()


def police(name="GV_Police_Sheriff_01"):
    return Police(name).build()


MODELS = {"GV_Sedan_01": sedan, "GV_Taxi_Yellow_01": taxi, "GV_Police_Sheriff_01": police}
