"""The US fire chief's SUV, the 1970s ambulance and the 1950s pumper. Built by rescue_fire2.py.

Parts and sizes are in docs/assets/briefs/fire-ems.md."""

import math

from mathutils import Vector as V

import agency_cars
import engines
import fresh_sedans as sedans
import fresh_vehicles as fv
import props_lib
import rescue_parts as rp
import rescue_vehicles as amb
import vehicle_lamps as lamp

RED, WHITE_STRIPE, INK = rp.US["fire_paint"]["red"]
FIRE = rp.US["words"]["fire"]


def door_word(p, s, x, text, middle, foot, h, ink, base):
    """A word cut into a side door's surface."""
    u = middle - s * rp.word_width(text, h) / 2
    marks = []
    for letter in text:
        w, outline, holes = rp.GLYPHS[letter]

        def place(q, u0=u):
            return (u0 + s * q[0] * h, foot + q[1] * h)

        outer = [place(q) for q in outline]
        inner = [[place(q) for q in hole] for hole in holes]
        marks.append((outer, [(ink, outer, inner)] + [(base, ring, []) for ring in inner]))
        u += s * (w + rp.SPACE) * h
    fv.inlay(p, s, x, *marks)                                   # one call: the face is cut round all the letters at once


class Chief(agency_cars.Deputy):
    """The chief's: a red SUV with a white roof, FIRE on the front doors, red and clear bar, amber at the back."""
    body = RED
    post_colour = RED
    door_colour = None
    roof_colour = "paint_white"

    def face(self):
        """The agency cars' face with its headlamps as lamps to light."""
        p, hw = self.p, self.hw
        fv.grille(p, 0.32, -2.405, 0.55, 0.75, bars=3)
        rp.headlamps(p, 0.575, -2.396, 0.68, 0.31, 0.09)
        for s in (-1, 1):
            fv.plate(p, fv.AMBER, s * 0.76, s * 0.83, -2.408, 0.635, 0.725, -1)
        fv.bumper(p, hw + 0.012, -2.395, -1, 0.37, 0.50)
        fv.span(p, fv.BLK, -0.80, 0.80, -2.38, -2.33, 0.28, 0.42)

    def door_paint(self, front):
        base = sedans.Sedan.door_paint(self, front)

        def paint(p, s, x_out, y0, y1):
            base(p, s, x_out, y0, y1)
            if front:
                door_word(p, s, abs(x_out), FIRE, (y0 + y1) / 2 - 0.03, 0.58, 0.2, INK, self.body)
        return paint

    def pillars(self, s):
        """The middle post in red, as wide as a car's: between the two doors' window frames."""
        super().pillars(s)
        p, hw, top = self.p, self.hw, self.ceiling - 0.004
        post = [(hw - 0.04, 0.205, 1.13), (hw - 0.04, 0.335, 1.13), (hw - 0.17, 0.335, top), (hw - 0.17, 0.205, top)]
        fv.hexa(p, RED, [(s * x, y, z) for x, y, z in post], [(s * (x - 0.03), y, z) for x, y, z in post])

    def fittings(self):
        self.light_bar()
        self.spotlight()
        self.radio()

    def light_bar(self):
        p, top = self.p, self.roof_top
        for x in (-0.48, 0.48):
            fv.span(p, fv.DARK, x - 0.05, x + 0.05, 0.14, 0.34, top - 0.002, top + 0.03)
        fv.span(p, fv.BLK, -0.68, 0.68, 0.12, 0.36, top + 0.028, top + 0.055)
        for x, role in ((-0.41, "main"), (0.0, "front_centre"), (0.41, "main")):
            rp.lamp_box(p, role, (x, 0.22, top + 0.1), (0.46 if x else 0.26, 0.16, 0.08))
        rp.lamp_box(p, "rear_centre", (0.0, 0.34, top + 0.09), (0.26, 0.04, 0.06), rear=True)
        for s in (-1, 1):
            rp.lamp_box(p, "main", (s * 0.3, -2.43, 0.66), (0.15, 0.03, 0.08))
            rp.lamp_box(p, "main", (s * 0.835, 2.42, 0.9), (0.07, 0.03, 0.14), rear=True)          # on the posts beside the gate


def chief(name="GV_Fire_Chief_01"):
    return Chief(name).build()


def wagon(name="GV_Ambulance_Classic_01"):
    """A long low car ambulance of the early 1970s: V8 nose, two-door cab, raised rear roof, chrome, small tail fins."""
    p = props_lib.Prop(name)
    body, stripe = "paint_white", rp.US["ambulance_paint"]["red"][1]
    hw, r, y_nose, y_cowl, y_cab, y1, rear = 1.0, 0.37, -3.2, -1.35, 0.2, 3.25, 1.85
    front = y_cowl - (r + rp.ARCH_GAP) - 0.07
    stripes = [(0.82, 0.875, stripe)]
    rp.wheels(p, [(front, r, hw), (rear, r, hw)], 0.22)
    rp.frame_rails(p, y_nose + 0.1, y1 - 0.05, 0.26, 0.38, half=0.4)
    rp.nose(p, body, hw, y_nose, y_cowl, 1.02, 1.04, 0.42, front, r, 0.3, stripes, word=rp.US["words"]["ambulance"], ink=stripe,
            engine="v8", size=sedans.V8_SIZE)
    rp.cab(p, body, hw, y_cowl, y_cab, 0.45, 1.02, 1.64, stripes)
    for s, face in ((1, "+x"), (-1, "-x")):
        rp.skirt(p, s, hw, y_cab, y1, 0.3, 0.82, body, [(rear, r)])
        rp.wall(p, s, hw, y_cab, y1, 0.82, 1.02, body, (), stripes)
        rp.arch_trim(p, s, hw, hw - 0.34, rear, r, 0.3)
        fv.span(p, fv.TRIM, s * hw, s * (hw + 0.012), y_cab + 0.05, y1 - 0.05, 0.93, 0.96)          # the chrome spear
        fv.prism(p, body, [(2.3, 1.019), (y1, 1.019), (y1 + 0.04, 1.24), (y1 - 0.15, 1.2)], s * (hw - 0.07), s * hw)   # fin
        xw = s * (hw - 0.09)
        fv.span(p, body, s * (hw - 0.13), xw, y_cab, y1 - 0.03, 1.019, 1.18)
        fv.span(p, body, s * (hw - 0.13), xw, y_cab, y1 - 0.03, 1.62, 1.9)
        for a, b in ((y_cab, y_cab + 0.14), (1.55, 1.68), (y1 - 0.2, y1 - 0.03)):
            fv.span(p, body, s * (hw - 0.13), xw, a, b, 1.179, 1.621)
        for a, b in ((y_cab + 0.14, 1.55), (1.68, y1 - 0.2)):
            quad = [(s * (hw - 0.11), y, z) for y, z in ((a, 1.18), (b, 1.18), (b, 1.62), (a, 1.62))]
            fv.frame(p, fv.TRIM, quad, 0.025)
            p.poly(fv.GLASS, quad, facing=(s, 0, 0))
        fv.span(p, body, s * (hw - 0.13), s * (hw - 0.001), y_cab, y1, 1.0, 1.02)                   # the shoulder
        rp.panel(p, body, face, s * (hw - 0.088), 0.6, 2.7, 1.67, 1.87, deep=0.01, text=rp.US["words"]["ambulance"], ink=stripe,
                 h=0.15, foot=1.695)
    half = hw - 0.14
    amb.rear_doors(p, hw, y1, 0.45, 1.66, body, stripes, half, win=(1.15, 1.5))
    fv.span(p, body, -(hw - 0.09), hw - 0.09, y1 - 0.05, y1 - 0.001, 1.659, 1.9)
    rp.roof(p, body, [(y_cab - 0.02, hw - 0.12, 1.64, 1.9), (0.55, hw - 0.09, 1.899, 1.96), (y1 + 0.01, hw - 0.09, 1.899, 1.96)])
    amb.interior_trim(p, 0.45, hw - rp.WALL, y_cab - 0.02, y1 - rp.WALL + 0.001, 1.9)
    amb.stretcher(p, 0.15, 0.6, 0.45)
    fv.FACTS[name][fv.CEILING] = 1.9
    for s in (-1, 1):                                                                                  # chrome bumper guards
        fv.span(p, fv.TRIM, s * 0.4, s * 0.48, y_nose - 0.24, y_nose - 0.19, 0.3, 0.6)
    rp.rear_step(p, hw, y1, y1 - 0.1, 0.30, 0.42, deep=0.16)          # under the rear doors' foot
    rp.tank(p, 1, hw - 0.3, 0.2, 1.1, 0.27, 0.11, frame_x=0.38)
    fv.driveline(p, y_cowl + 0.2, rear - 0.3, rear, 0.24, r)
    for y, z in ((-0.45, 1.79), (2.9, 2.04)):                                                          # beacons on their bases
        fv.span(p, fv.TRIM, -0.14, 0.14, y - 0.14, y + 0.14, z - 0.1, z + 0.006)
        rp.lamp_box(p, "main", (0.0, y, z + 0.085), (0.2, 0.2, 0.15))
    for s in (-1, 1):
        rp.lamp_box(p, "main", (s * 0.62, 0.62, 2.02), (0.2, 0.16, 0.1))
    return p


HOOD_TOP = 1.74


def rounded(y, half, z0, z1, n=10):
    """A hood's cross section: upright sides to z0 and a half ellipse up to z1."""
    arc = [V((half * math.cos(math.pi * k / n), y, z0 + (z1 - z0) * math.sin(math.pi * k / n))) for k in range(n + 1)]
    return arc + [V((-half, y, z0 - 0.02)), V((half, y, z0 - 0.02))]


def rear_fender(p, s, hw, y, r):
    """A round fender standing out from the body's side over a rear wheel, its outer edge rounded off."""
    arch = r + rp.ARCH_GAP

    def section(t):
        def at(x, radius):
            return (s * x, y - radius * math.cos(t), r + radius * math.sin(t))
        return [at(hw - 0.002, arch + 0.012), at(hw + 0.1, arch + 0.012), at(hw + 0.1, arch + 0.085), at(hw - 0.002, arch + 0.175)]

    steps = [math.pi * (0.04 + 0.92 * k / 10) for k in range(11)]
    for a, b in zip(steps, steps[1:]):
        fv.hexa(p, RED, section(a), section(b))


def _old_front(p, hw, r, front, rear):
    for s in (-1, 1):                                                                # rounded front fenders
        arch = r + rp.ARCH_GAP
        angles = [math.pi * (0.04 + 0.92 * k / 10) for k in range(11)]
        low = [(front - arch * math.cos(a), r + arch * math.sin(a)) for a in angles]
        high = [(front - (arch + 0.13) * math.cos(a), r + (arch + 0.13) * math.sin(a)) for a in reversed(angles)]
        fv.prism(p, RED, low + high, s * 0.6, s * hw)
        fv.span(p, fv.DARK, s * 0.44, s * 0.62, front - 0.1, front + 0.1, 0.66, r + arch + 0.01)      # its bracket
        fv.span(p, fv.TRIM, s * 0.72, s * hw, front + arch + 0.02, rear - arch - 0.02, 0.56, 0.62)    # running board
        fv.span(p, fv.DARK, s * 0.44, s * 0.75, -0.9, -0.75, 0.54, 0.6)
        fv.span(p, fv.DARK, s * 0.44, s * 0.75, 0.7, 0.85, 0.54, 0.6)
        p.cyl(fv.TRIM, (s * 0.68, -3.13, 1.14), 0.13, 0.16, n=12, axis="y")          # headlamps on stalks
        with lamp.node(p, "Head_L" if s > 0 else "Head_R", (s * 0.68, -3.2112, 1.14)):
            fv.disc(p, rp.HEAD_LENS, "y", (s * 0.68, -3.2112, 1.14), 0.1, 12, -1)
        rp.head_marker(p, "Head_L" if s > 0 else "Head_R", (s * 0.68, -3.33, 1.14))
        fv._rod(p, fv.DARK, (s * 0.68, -3.1, 1.04), (s * 0.45, -3.05, 0.95), 0.05)


def _old_cab(p, y_cowl):
    # open cab: cowl, windscreen frame, floor, seat
    fv.span(p, RED, -0.82, 0.82, y_cowl, y_cowl + 0.3, 0.66, 1.62)
    for s in (-1, 1):                                                             # the door posts beside the cowl
        fv.span(p, RED, s * 0.81, s * 0.97, y_cowl, y_cowl + 0.29, 0.66, 1.45)
        fv.span(p, fv.BLK, s * 0.905, s * 0.915, y_cowl + 0.27, y_cowl + 0.33, 0.66, 1.42)          # behind the hinge
    fv.span(p, fv.FLOOR, -0.95, 0.95, y_cowl + 0.29, -0.25, 0.74, 0.8)
    for s in (-1, 1):                                                             # the sill under each door, and the lip behind their seam
        fv.span(p, RED, s * 0.9, s * 0.97, y_cowl + 0.289, -0.449, 0.66, 0.72)
        fv.span(p, fv.BLK, s * 0.918, s * 0.928, y_cowl + 0.29, -0.45, 0.714, 0.74)
    screen = ((y_cowl + 0.08, 1.63), (y_cowl + 0.2, 2.2))
    for s, side in ((1, "L"), (-1, "R")):
        for x in (s * 0.02, s * 0.76):
            fv._rod(p, fv.TRIM, (x, screen[0][0], screen[0][1] - 0.03), (x, screen[1][0], screen[1][1]), 0.035)
        quad = [(s * x, y, z) for x, (y, z) in ((0.03, screen[0]), (0.75, screen[0]), (0.75, screen[1]), (0.03, screen[1]))]
        fv.frame(p, fv.TRIM, quad, 0.025)
        p.poly(fv.GLASS, quad, facing=(0, -1, 0))
        rp.flush_door(p, f"{fv.FRONT_DOOR}{side}", s, 0.97, y_cowl + 0.3, -0.45, 0.72, 1.38, RED, limit=80.0, proud=-0.012)
        fv.span(p, RED, s * 0.9, s * 0.97, -0.45, -0.25, 0.7, 1.45)
    hip = 0.8 + fv.SEAT_DROP
    with fv.tag(p, fv.CABIN_TAG):
        fv.dashboard(p, 0.8, y_cowl + 0.27, y_cowl + 0.42, hip, -0.5, screen)
        fv.pedals(p, 0.5, y_cowl + 0.31, 0.8)
        fv.steering_wheel(p, (0.5, y_cowl + 0.6, hip + 0.36), 0.23, (0.5, y_cowl + 0.42, hip + 0.2))
        hips = [(0.5, -0.62, hip), (-0.5, -0.62, hip)]
        fv.bench_seat(p, hips, 0.8, 0.55, 0.62, 0.85, base_from=-0.2)
    for n, at in enumerate(hips, 1):
        fv.seat_mark(p, n, at)


def _old_side(p, s, hw, r, rear, y1):
    """One side of the 1950s body: skirt, pump panel, rear fender, a locker and the word."""
    door = (2.82, 3.74, 0.72, 1.17)                       # its frame ends under the hose bed's floor
    rp.skirt(p, s, hw, 0.9, 2.7, 0.62, 1.7, RED, [(rear, r)])
    rp.skirt(p, s, hw, 2.7, y1, 0.62, door[2], RED)
    rp.wall(p, s, hw, 2.7, y1, door[2], 1.7, RED, [door])
    side = "L" if s > 0 else "R"
    rp.compartment(p, f"Locker_{side}1", s, hw, *door, RED, f"Cargo_{1 if s > 0 else 2}", depth=0.4)
    fv.span(p, fv.TRIM, s * (hw - 0.06), s * hw, -0.25, 0.9, 0.66, 1.75)        # the pump panel
    for k, (y, z) in enumerate(((0.0, 1.5), (0.3, 1.5), (0.6, 1.5))):
        fv.disc(p, "gold", "x", (s * (hw + 0.004), y, z), 0.1, 10, s, deep=0.03)
        fv.disc(p, "label_white", "x", (s * (hw + 0.0055), y, z), 0.07, 10, s)
    for y, z in ((0.1, 1.05), (0.55, 1.05)):
        p.cyl("gold", (s * (hw + 0.04), y, z), 0.11, 0.09, n=10, axis="x")
        fv.disc(p, fv.BLK, "x", (s * (hw + 0.086), y, z), 0.04, 8, s)
    rp.arch_trim(p, s, hw, hw - 0.6, rear, r, 0.62)
    rear_fender(p, s, hw, rear, r)
    rp.panel(p, RED, "+x" if s > 0 else "-x", s * (hw + 0.008), 2.7, 3.7, 1.35, 1.62, deep=0.02, text=FIRE, ink=INK, h=0.18,
             foot=1.39)


BELL = (-3.48, 1.08)                                 # (y, z) of the bell's pin, over the front bumper


def _old_bell(p):
    y, z = BELL
    for s in (-1, 1):                                                                # its yoke on the bumper
        fv._rod(p, fv.TRIM, (s * 0.35, y, 0.69), (s * 0.35, y, z + 0.02), 0.035)
    fv._rod(p, fv.TRIM, (-0.36, y, z), (0.36, y, z), 0.025)
    with p.part("Bell", pivot=(0.0, y, z), kind=fv.HINGE, axis="y", limit=35.0):
        fv._rod(p, fv.TRIM, (0.0, y, z), (0.0, y, z - 0.1), 0.012)                    # its hanger, so that the bell clears the bar
        p.loft_rings(rp.BRASS, [[V((rad * math.cos(math.tau * k / 12), y + rad * math.sin(math.tau * k / 12), h))
                                 for k in range(12)] for h, rad in ((z - 0.33, 0.13), (z - 0.27, 0.1), (z - 0.14, 0.08), (z - 0.09, 0.03))])


def _old_hood(p, y0, y1, half0, half1):
    """Two side-opening halves hinged along a level centre line, as the real ones: they lift away from cowl and windscreen."""
    z0, z1 = 1.34, HOOD_TOP
    fv._rod(p, fv.TRIM, (0, y0 - 0.02, z1 - 0.012), (0, y1 + 0.02, z1 - 0.012), 0.012)        # the hinge rod
    loft_y = ((y0, half0), (y1, half1))
    for s, side in ((1, "L"), (-1, "R")):
        with p.part(f"Hood_{side}", pivot=(0.0, y1, z1), kind=fv.HINGE, axis="y", limit=-60.0 * s):
            for k in range(5):                                                       # the curved leaf, a shell 2 cm thick
                ends = []
                for y, half in loft_y:
                    def at(n, in_by, y=y, half=half):
                        a = math.pi / 2 * n / 5
                        x = max(0.008, (half - in_by) * math.cos(a))
                        return (s * x, y, z0 + (z1 - z0 - in_by) * math.sin(a))
                    ends.append([at(k, 0.0), at(k + 1, 0.0), at(k + 1, 0.02), at(k, 0.02)])
                fv.hexa(p, RED, *ends)


def classic(name="GV_Fire_Classic_01"):
    """A 1950s pumper: rounded hood and fenders, open cab, running boards, bell, hose bed."""
    p = props_lib.Prop(name)
    hw, r, front, rear, y1 = 1.15, 0.5, -2.45, 2.0, 3.85
    rp.wheels(p, [(front, r, hw), (rear, r, hw)], 0.28, dual=(1,))
    rp.frame_rails(p, -3.3, y1 - 0.1, 0.5, 0.68)
    _old_front(p, hw, r, front, rear)
    # the radiator shell and the hood over the engine
    y_grille, y_cowl = -3.3, -1.55
    p.loft_rings(fv.TRIM, [rounded(y_grille, 0.47, 1.35, HOOD_TOP), rounded(y_grille + 0.12, 0.47, 1.35, HOOD_TOP)])
    p.loft_rings(RED, [rounded(y_cowl, 0.57, 1.34, HOOD_TOP), rounded(y_cowl + 0.06, 0.57, 1.34, HOOD_TOP)])     # the scuttle
    fv.span(p, fv.TRIM, -0.47, 0.47, y_grille, y_grille + 0.12, 0.66, 1.332)
    fv.grille(p, 0.36, y_grille - 0.012, 0.78, 1.52, bars=7)
    for s in (-1, 1):
        fv.span(p, RED, s * 0.44, s * 0.48, y_grille + 0.12, y_cowl, 0.66, 1.337)     # up to the hood, so it shuts
    _old_hood(p, y_grille + 0.123, y_cowl - 0.003, 0.47, 0.56)
    fv.span(p, fv.DARK, -0.44, 0.44, y_grille + 0.12, y_cowl, 0.66, 0.69)
    with fv.tag(p, fv.ENGINE):
        engines.place(p, "v8", (0.0, -2.4, 0.66), scale=sedans.V8_SIZE)
    _old_cab(p, y_cowl)
    # body: lockers each side, pump panel, hose bed, rear fenders
    for s in (1, -1):
        _old_side(p, s, hw, r, rear, y1)
    fv.span(p, RED, -hw, hw, -0.3, -0.25, 0.66, 1.75)
    fv.span(p, RED, -hw, hw, y1 - 0.05, y1 - 0.001, 0.62, 1.7)
    fv.span(p, fv.DARK, -hw + 0.02, hw - 0.02, -0.26, y1 - 0.04, 1.2, 1.26)         # the hose bed's floor
    for k in range(6):
        x = -0.8 + k * 0.32
        fv.span(p, "linen" if k % 2 else "hay", x - 0.14, x + 0.14, 0.95, 3.7, 1.259, 1.66 + 0.04 * (k % 3))
    for s in (-1, 1):                                                                # ground ladder and suction hose
        fv._rod(p, fv.TRIM, (s * (hw - 0.02), 0.9, 1.78), (s * (hw - 0.02), y1 - 0.1, 1.78), 0.04)
        for y in (1.0, 3.6):
            fv.span(p, fv.DARK, s * (hw - 0.04), s * hw, y, y + 0.05, 1.69, 1.78)
    fv._barrel(p, fv.TYRE, (hw + 0.06, 2.3, 1.78), 0.08, 3.0, "y", n=10)
    for y in (1.0, 3.6):
        fv.span(p, fv.DARK, hw - 0.01, hw + 0.07, y, y + 0.05, 1.75, 1.8)
    _old_bell(p)
    fv.span(p, fv.TRIM, -0.9, 0.9, -3.5, -3.34, 0.55, 0.7)                           # bumper
    for s in (-1, 1):
        fv.span(p, fv.DARK, s * 0.34, s * 0.44, -3.35, -3.2, 0.56, 0.66)
    rp.rear_step(p, hw, y1, y1 - 0.15, 0.42, 0.62, deep=0.35)
    rp.tank(p, 1, hw - 0.4, -0.2, 0.8, 0.4, 0.15, frame_x=0.44)
    fv.driveline(p, -1.6, 1.6, rear, 0.44, r)
    fv.span(p, fv.TRIM, -0.09, 0.09, y_cowl + 0.12, y_cowl + 0.28, 1.619, 1.7)       # the beacon's foot
    rp.lamp_box(p, "main", (0.0, y_cowl + 0.2, 2.3), (0.16, 0.16, 0.14))
    fv._rod(p, fv.TRIM, (0.0, y_cowl + 0.2, 1.69), (0.0, y_cowl + 0.2, 2.23), 0.03)
    for s in (-1, 1):
        rp.lamp_box(p, "main", (s * 0.95, -3.0, 1.1), (0.14, 0.1, 0.14))
        fv._rod(p, fv.DARK, (s * 0.95, -3.0, 1.0), (s * 0.95, -2.9, 0.9), 0.04)
        rp.lamp_box(p, "main", (s * (hw - 0.15), y1 + 0.02, 1.45), (0.14, 0.045, 0.14), rear=True)
    return p


BUILDERS = {"GV_Fire_Chief_01": chief, "GV_Ambulance_Classic_01": wagon, "GV_Fire_Classic_01": classic}
