"""Electronics (decor.py builds them). Recognisable at 256 px:
  CRT television a grey set with a round-cornered screen and rabbit ears on a low wooden cabinet, a stepped back
  radio          a 1950s table radio: slatted speaker, round dial, two knobs, a handle, a whip aerial
  monitor        a thin flat screen on a neck and an oval foot
  laptop         an open clamshell with rows of keys, a trackpad and a tilted screen
  CB radio       a squat box and a hand microphone on a coiled lead
  handheld radio a tall body with a long aerial and a side key
  mobile phone   a flat slab with lit app squares
  telephones     rotary: white dial and handset on horns; landline: metal keypad, handset down the left
  camera         a bullet camera with a sun hood on a wall arm
  switch, keyboard, tower, intercom  a rocker on a plate; rows of keys; drive slots and a lit button; slats and a red button
"""

from math import cos, pi, radians, sin

from mathutils import Vector

import common
from props_lib import Prop, lathe
from decor_shapes import (BLACK, COPPER, ELECTRONICS, GALV, GLOW_GREEN, GREY, METAL, RED, SCREEN, SHADE, TRIM, WHITE, WOOD_DARK, WOOD_LIGHT, YELLOW,
                          blob, block, flat, piece, post, prism, rrect, side_prism, slab, tube, turned, paint)


@piece(ELECTRONICS, "TV_CRT")
def tv_crt():
    p = Prop("GD_TV_CRT_01")
    for sx in (-1, 1):
        for y in (-0.190, 0.190):
            post(p, TRIM, (sx * 0.270, y, 0.0), (sx * 0.250, y * 0.95, 0.065), 0.014, 0.024)
    block(p, WOOD_DARK, (0, -0.005), (0.600, 0.460), 0.012, 0.055, 0.345, steps=1)
    block(p, WOOD_DARK, (0, -0.012), (0.600, 0.476), 0.012, 0.340, 0.366, steps=1)
    for sx in (-1, 1):
        prism(p, WOOD_DARK, turned(sx * 0.140, 0.197, 0.262, 0.236), -0.243, -0.232)
        p.cyl(YELLOW, (sx * 0.030, -0.247, 0.210), 0.012, 0.012, n=8, axis="y")
        for z in (0.140, 0.255):
            p.cyl(GALV, (sx * 0.2720, -0.2420, z), 0.0075, 0.040, n=8)          # the door's hinges
    slab(p, GREY, (0, 0.557), (0.560, 0.388), 0.050, -0.236, 0.130, 0.016, steps=1)
    slab(p, METAL, (-0.070, 0.557), (0.384, 0.332), 0.085, -0.244, -0.230, 0.004)
    slab(p, SCREEN, (-0.070, 0.557), (0.350, 0.298), 0.075, -0.250, -0.238, 0.007)
    for z in (0.680, 0.605):
        p.cyl(METAL, (0.200, -0.240, z), 0.030, 0.016, n=8, axis="y")
        paint(p, METAL, [(WHITE, turned(0.200, z + 0.015, 0.006, 0.022))], where=lambda c: abs(c.y + 0.248) < 0.0002)          # the pointer
    for k in range(4):
        p.box(METAL, (0.200, -0.236, 0.425 + 0.032 * k), (0.096, 0.008, 0.014))
    slab(p, GREY, (0, 0.545), (0.440, 0.300), 0.040, 0.122, 0.272, 0.014, steps=1)
    slab(p, GREY, (0, 0.530), (0.280, 0.200), 0.030, 0.264, 0.376, 0.012, steps=1)
    for k in range(3):
        p.box(METAL, (0, 0.165 + 0.035 * k, 0.695), (0.300, 0.016, 0.006))
        p.box(METAL, (0, 0.378, 0.490 + 0.036 * k), (0.200, 0.004, 0.014))
    lathe(p, METAL, [(0.750, 0.055), (0.776, 0.030)], n=8, cy=-0.04)
    for s in (-1, 1):
        tube(p, GALV, [(s * 0.012, -0.04, 0.770), (s * 0.165, -0.04, 0.832)], 0.0045, n=4)
        blob(p, GALV, (s * 0.165, -0.04, 0.832), (0.008, 0.008, 0.008), n=5, rings=1)
    return p


@piece(ELECTRONICS, "Radio_Retro")
def radio_retro():
    p = Prop("GD_Radio_Retro_01")
    for sx in (-1, 1):
        for y in (-0.045, 0.060):
            post(p, BLACK, (sx * 0.150, y, 0.0), (sx * 0.150, y, 0.022), 0.012, 0.017)
    slab(p, WOOD_LIGHT, (0, 0.142), (0.400, 0.256), 0.055, -0.078, 0.085, 0.016)
    slab(p, SHADE, (-0.076, 0.142), (0.196, 0.190), 0.030, -0.086, -0.070, 0.004)
    for k in range(5):
        p.box(WOOD_DARK, (-0.076, -0.0875, 0.082 + 0.030 * k), (0.166, 0.006, 0.012))
    p.cyl(COPPER, (0.100, -0.082, 0.180), 0.066, 0.012, n=14, axis="y")
    p.cyl("horn_cream", (0.100, -0.088, 0.180), 0.054, 0.006, n=14, axis="y")
    paint(p, "horn_cream", [(RED, turned(0.114, 0.196, 0.007, 0.052, -40))], where=lambda c: abs(c.y + 0.091) < 0.0002)          # the needle
    p.cyl(BLACK, (0.100, -0.092, 0.180), 0.009, 0.008, n=6, axis="y")
    for x in (0.064, 0.140):
        p.cyl(BLACK, (x, -0.087, 0.078), 0.022, 0.022, n=8, axis="y", top_radius=0.022)
    handle = [(-0.110, 0, 0.262), (-0.092, 0, 0.305), (-0.050, 0, 0.320), (0.050, 0, 0.320), (0.092, 0, 0.305), (0.110, 0, 0.262)]
    tube(p, BLACK, handle, 0.010, n=6)
    post(p, GALV, (0.150, 0.050, 0.262), (0.150, 0.050, 0.285), 0.013, 0.010)
    tube(p, GALV, [(0.150, 0.050, 0.278), (0.190, 0.050, 0.512)], [0.0050, 0.0035], n=5)
    blob(p, GALV, (0.1902, 0.050, 0.512), (0.007, 0.007, 0.007), n=5, rings=1)
    return p


@piece(ELECTRONICS, "Monitor")
def monitor():
    p = Prop("GD_Monitor_01")
    block(p, GREY, (0, 0), (0.260, 0.200), 0.070, 0.0, 0.020, steps=3)
    side_prism(p, GREY, [(0.040, 0.015), (0.020, 0.200), (0.052, 0.200), (0.082, 0.015)], 0.035, 0.008)
    slab(p, GREY, (0, 0.300), (0.460, 0.310), 0.020, -0.010, 0.030, 0.006)
    slab(p, GREY, (0, 0.295), (0.260, 0.180), 0.050, 0.022, 0.060, 0.014)
    prism(p, SCREEN, turned(0, 0.308, 0.424, 0.262), -0.014, -0.006)
    p.box(GLOW_GREEN, (0.190, -0.011, 0.160), (0.014, 0.004, 0.006))
    return p


@piece(ELECTRONICS, "Laptop")
def laptop():
    p = Prop("GD_Laptop_01")
    block(p, GREY, (0, 0), (0.340, 0.240), 0.018, 0.0, 0.018, 0.004)
    for row in range(4):
        for k in range(9):
            p.box(BLACK, (-0.128 + 0.032 * k, -0.008 + 0.027 * row, 0.0185), (0.026, 0.020, 0.004))
    p.box(METAL, (0, -0.070, 0.0182), (0.110, 0.062, 0.002))
    lid = [(0.098, 0.016), (0.140, 0.244), (0.151, 0.242), (0.110, 0.012)]
    side_prism(p, GREY, lid, 0.170, 0.004)
    screen = [(0.1018, 0.040), (0.1360, 0.226), (0.1400, 0.226), (0.1058, 0.040)]
    side_prism(p, SCREEN, screen, 0.152, 0.001)
    for x in (-0.120, 0.120):
        p.cyl(METAL, (x, 0.104, 0.020), 0.0095, 0.052, n=8, axis="x")          # the hinges the lid stands on
    return p


def _buttons(p, colour, x0, y0, z, cols, rows, pitch, size, slope=0.0):
    """A grid of square buttons on a face that rises `slope` per metre towards the back."""
    for r in range(rows):
        for c in range(cols):
            y = y0 + r * pitch[1]
            p.box(colour, (x0 + c * pitch[0], y, z + slope * (y - y0)), (size[0], size[1], 0.006))


@piece(ELECTRONICS, "Radio_CB")
def radio_cb():
    """A vehicle CB set: a squat black box with a channel window and knobs, and a hand microphone on a coiled lead."""
    p = Prop("GD_Radio_CB_01")
    slab(p, BLACK, (-0.022, 0.035), (0.156, 0.070), 0.008, -0.060, 0.070, 0.005, steps=1)
    slab(p, METAL, (-0.022, 0.035), (0.144, 0.058), 0.006, -0.066, -0.056, 0.003, steps=1)
    p.box("glow_amber", (-0.050, -0.067, 0.044), (0.048, 0.004, 0.022))
    for x in (-0.066, -0.032, 0.022):
        p.cyl(GALV, (x, -0.071, 0.020 if x < 0 else 0.038), 0.011, 0.012, n=8, axis="y")
    slab(p, BLACK, (0.078, 0.038), (0.044, 0.066), 0.014, -0.072, -0.040, 0.008, steps=1)
    for k in range(3):
        p.box(GALV, (0.078, -0.073, 0.028 + 0.012 * k), (0.024, 0.004, 0.005))
    p.box(METAL, (0.055, -0.048, 0.040), (0.014, 0.012, 0.022))
    coil = [(0.078 + 0.011 * (k % 2), -0.056 + 0.006 * k, 0.012 + 0.0015 * (k % 2)) for k in range(12)]
    tube(p, BLACK, [(0.078, -0.056, 0.012)] + coil[1:] + [(0.052, 0.020, 0.018)], 0.0038, n=4)
    return p


@piece(ELECTRONICS, "Radio_Handheld")
def radio_handheld():
    """A walkie-talkie: a tall black body, a long rubber aerial, a knob on top, a small screen, speaker slats and a side key."""
    p = Prop("GD_Radio_Handheld_01")
    slab(p, BLACK, (0, 0.098), (0.060, 0.196), 0.012, -0.018, 0.018, 0.005, steps=1)
    prism(p, GREY, turned(0, 0.140, 0.044, 0.038), -0.0205, -0.016)
    p.box(GLOW_GREEN, (-0.004, -0.021, 0.142), (0.026, 0.003, 0.016))
    for k in range(5):
        p.box(GREY, (0, -0.019, 0.040 + 0.014 * k), (0.042, 0.004, 0.006))
    p.box(GREY, (-0.0305, 0, 0.120), (0.006, 0.016, 0.044))
    tube(p, BLACK, [(-0.015, 0, 0.192), (-0.015, 0, 0.225)], 0.010, n=8)
    tube(p, BLACK, [(-0.015, 0, 0.222), (-0.015, 0, 0.332)], [0.0075, 0.0055], n=8)
    blob(p, BLACK, (-0.015, 0, 0.333), (0.0065, 0.0065, 0.007), n=6, rings=1)
    post(p, GREY, (0.014, 0, 0.192), (0.014, 0, 0.214), 0.010, 0.010, n=10)
    return p


@piece(ELECTRONICS, "MobilePhone")
def mobile_phone():
    """A smartphone lying face up: rounded corners, a dark screen with three lit app rows, a camera dot."""
    p = Prop("GD_MobilePhone_01")
    block(p, BLACK, (0, 0), (0.070, 0.140), 0.012, 0.0, 0.0085, 0.002, steps=2)
    flat(p, "metal_dark", rrect(0, -0.001, 0.062, 0.126, 0.008), 0.0075, 0.0095)
    for row, colour in enumerate((GLOW_GREEN, "glow_amber", "glow_red")):
        for c in range(3):
            p.box(colour, (-0.018 + 0.018 * c, -0.012 + 0.020 * row, 0.0095), (0.011, 0.011, 0.001))
    p.box(WHITE, (0, 0.046, 0.0095), (0.040, 0.008, 0.001))
    p.cyl(GALV, (0, 0.066, 0.0085), 0.0028, 0.002, n=8)
    p.box(GALV, (0.0355, 0.020, 0.004), (0.002, 0.020, 0.004))
    return p


def _handset(p, colour, x, y, z, span, along="x", size=1.0):
    """A telephone handset: a bar with a fat cup at each end, its ends `span` apart, the cups' undersides at z."""
    step = Vector((1, 0, 0)) if along == "x" else Vector((0, 1, 0))
    base = Vector((x, y, z))
    for s in (-1, 1):
        end = base + step * (s * span / 2)
        post(p, colour, tuple(end), tuple(end + Vector((0, 0, 0.030 * size))), 0.030 * size, 0.024 * size, n=10)
    up = Vector((0, 0, 0.030 * size))
    bar = [base - step * span / 2 + up * 0.8, base - step * span / 4 + up * 1.45, base + step * span / 4 + up * 1.45, base + step * span / 2 + up * 0.8]
    tube(p, colour, bar, 0.014 * size, n=6)


def _cord(p, colour, start, end, turns=14, wide=0.007):
    a, b = Vector(start), Vector(end)
    path = [a.lerp(b, k / turns) + Vector((0, 0, wide if k % 2 else 0.0)) for k in range(turns + 1)]
    tube(p, colour, path, 0.0032, n=4)


@piece(ELECTRONICS, "RotaryPhone")
def rotary_phone():
    """A black rotary telephone: sloped body, a white dial with finger holes, the handset across two cradle horns, a coiled cord."""
    p = Prop("GD_RotaryPhone_01")
    side_prism(p, BLACK, [(-0.110, 0.0), (-0.110, 0.030), (0.010, 0.112), (0.085, 0.112), (0.108, 0.0)], 0.105, 0.012)
    tilt = 0.6013                                    # the sloped face's angle
    up = Vector((0, -sin(tilt), cos(tilt)))
    mid = Vector((0, -0.050, 0.071))
    tube(p, WHITE, [mid - up * 0.004, mid + up * 0.009], 0.052, n=12)
    side = Vector((0, cos(tilt), sin(tilt)))
    for k in range(9):
        a = radians(30 * k - 30)
        at = mid + Vector((1, 0, 0)) * (0.036 * cos(a)) + side * (0.036 * sin(a))
        tube(p, BLACK, [at + up * 0.006, at + up * 0.012], 0.0085, n=6)
    tube(p, BLACK, [mid + up * 0.006, mid + up * 0.014], 0.014, n=8)
    for x in (-0.070, 0.070):
        post(p, BLACK, (x, 0.050, 0.108), (x, 0.050, 0.140), 0.018, 0.012, n=8)
    _handset(p, BLACK, 0.0, 0.050, 0.140, 0.195, size=1.15)
    _cord(p, BLACK, (-0.128, 0.050, 0.150), (-0.100, -0.055, 0.008))
    return p


def landline_phone():
    """A push-button desk telephone: a black wedge with a keypad of metal keys and the handset lying along its left side."""
    p = Prop("GE_LandlinePhone_01")
    side_prism(p, BLACK, [(-0.118, 0.0), (-0.118, 0.028), (0.112, 0.074), (0.118, 0.0)], 0.122, 0.010)
    _buttons(p, GALV, -0.012, -0.078, 0.038, 3, 4, (0.036, 0.034), (0.024, 0.021), slope=0.2)
    p.box(GALV, (0.024, 0.072, 0.0660), (0.100, 0.022, 0.006), rot=(11.3, 0, 0))
    for y in (-0.074, 0.066):
        p.box(BLACK, (-0.075, y, 0.064), (0.050, 0.040, 0.030))
    _handset(p, BLACK, -0.075, -0.004, 0.076, 0.160, along="y", size=1.05)
    _cord(p, BLACK, (-0.082, -0.102, 0.088), (-0.136, -0.090, 0.046), turns=6)         # out of the handset, clear of the edge,
    _cord(p, BLACK, (-0.136, -0.090, 0.046), (-0.119, -0.052, 0.018), turns=6)         # and into the side of the base
    return p


@piece(ELECTRONICS, "SecurityCamera")
def security_camera():
    """A wall-mounted bullet camera: a plate and arm, a white-grey body with a sun hood, a glass lens and a red light."""
    p = Prop("GD_SecurityCamera_01")
    slab(p, GREY, (0, -0.010), (0.080, 0.090), 0.016, 0.066, 0.080, 0.004, steps=1)
    tube(p, METAL, [(0, 0.070, -0.022), (0, 0.010, -0.026), (0, -0.040, -0.002)], 0.011, n=6)
    blob(p, METAL, (0, -0.040, -0.002), (0.016, 0.016, 0.016), n=8, rings=2)
    body = [Vector((0, 0.000, 0.012)), Vector((0, -0.160, -0.022))]
    tube(p, GREY, body, 0.033, n=10)
    tube(p, METAL, [(0, -0.152, -0.020), (0, -0.182, -0.027)], 0.030, n=10)
    tube(p, "glass", [(0, -0.180, -0.027), (0, -0.188, -0.0285)], 0.019, n=10)
    hood = [(0.010, 0.040), (-0.182, 0.001), (-0.182, 0.011), (0.010, 0.050)]
    side_prism(p, GREY, hood, 0.030, 0.004)
    p.box(GREY, (0, -0.070, 0.030), (0.020, 0.060, 0.016))
    blob(p, "glow_red", (0.018, -0.182, -0.008), (0.0055, 0.0055, 0.0055), n=6, rings=1)
    return p


@piece(ELECTRONICS, "LightSwitch")
def light_switch():
    """A wall light switch: a bevelled white plate, two screws and a rocker lever thrown up."""
    p = Prop("GD_LightSwitch_01")
    slab(p, WHITE, (0, 0), (0.080, 0.120), 0.008, -0.006, 0.006, 0.004, steps=1)
    prism(p, GREY, turned(0, 0, 0.030, 0.054), -0.008, -0.004)
    side_prism(p, WHITE, [(-0.006, -0.008), (-0.024, 0.014), (-0.020, 0.024), (-0.006, 0.014)], 0.008, 0.002)
    for z in (-0.042, 0.042):
        p.cyl(GREY, (0, -0.007, z), 0.0055, 0.004, n=8, axis="y")
    return p


@piece(ELECTRONICS, "Keyboard")
def keyboard():
    """A desktop keyboard: a sloped grey base with rows of dark keys, a long space bar and a number block."""
    p = Prop("GD_Keyboard_01")
    side_prism(p, GREY, [(-0.081, 0.0), (-0.081, 0.012), (0.081, 0.024), (0.081, 0.0)], 0.220, 0.006)

    def key(x, y, w):
        p.box(BLACK, (x, y, 0.0205 + 0.074 * y), (w, 0.022, 0.008), rot=(4.2, 0, 0))

    for r in range(1, 5):
        for c in range(11):
            key(-0.196 + 0.027 * c + 0.004 * (r % 2), -0.062 + 0.029 * r, 0.022)
        for c in range(3):
            key(0.133 + 0.027 * c, -0.062 + 0.029 * r, 0.022)
    for x, w in ((-0.182, 0.042), (-0.134, 0.042), (-0.038, 0.130), (0.058, 0.042), (0.106, 0.042), (0.166, 0.062)):
        key(x, -0.062, w)
    return p


@piece(ELECTRONICS, "ComputerTower")
def computer_tower():
    """A beige-grey tower case: a front bezel with a disc drive, slots, a round power button with a green light, vents on the side."""
    p = Prop("GD_ComputerTower_01")
    block(p, GREY, (0, 0.004), (0.196, 0.442), 0.012, 0.016, 0.440, 0.006, steps=1)
    slab(p, GREY, (0, 0.228), (0.200, 0.418), 0.012, -0.234, -0.212, 0.006, steps=1)
    for z in (0.392, 0.352):
        p.box(METAL, (0, -0.2355, z), (0.150, 0.004, 0.028))
        p.box(GREY, (0.050, -0.2385, z - 0.006), (0.022, 0.003, 0.005))
    for k in range(5):
        p.box(METAL, (0, -0.2355, 0.070 + 0.022 * k), (0.130, 0.004, 0.009))
    p.cyl(METAL, (0, -0.236, 0.264), 0.024, 0.006, n=12, axis="y")
    p.cyl(GLOW_GREEN, (0, -0.2395, 0.264), 0.011, 0.004, n=10, axis="y")
    for k in range(6):
        paint(p, GREY, [(METAL, turned(-0.030 - 0.026 * k, 0.140, 0.010, 0.120))], view=(-1, 0, 0), where=lambda c: c.x < -0.09)
    for x in (-0.075, 0.075):
        for y in (-0.180, 0.180):
            p.box(BLACK, (x, y, 0.009), (0.030, 0.040, 0.018))
    return p


@piece(ELECTRONICS, "Intercom")
def intercom():
    """A wall intercom: a dark backing plate, a grey speaker face with slats and a big red call button."""
    p = Prop("GD_Intercom_01")
    slab(p, METAL, (0, 0), (0.120, 0.200), 0.014, 0.000, 0.020, 0.005, steps=1)
    slab(p, GREY, (0, 0.026), (0.096, 0.118), 0.012, -0.012, 0.004, 0.005, steps=1)
    for k in range(5):
        p.box(METAL, (0, -0.013, -0.012 + 0.019 * k), (0.064, 0.004, 0.008))
    p.cyl(GREY, (0, -0.004, -0.058), 0.026, 0.010, n=12, axis="y")
    p.cyl(RED, (0, -0.015, -0.058), 0.019, 0.016, n=12, axis="y")
    p.box(GLOW_GREEN, (0.030, -0.001, 0.090), (0.012, 0.004, 0.008))
    return p
