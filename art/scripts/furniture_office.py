"""Office furniture: desks, the meeting table, the chair, filing, the whiteboard, the bin and the cubicle kit. office.py builds these.

Blender axes: x right, y back, z up, the front is -y; metres. The cubicle kit works on a 1.5 m module.
"""

from math import cos, pi, radians, sin

from mathutils import Vector

import props_lib
from furniture_shapes import flap_hinge, BLACK, DARK, GALV, GREY, IRON, OFFICE, WHITE, ajar, extrude, pad, stroke, tube

LAMINATE = "laminate"
PALE = "fabric_grey"                     # the chair's arm pads and casters, against its black base
STEEL_GREY = "office_grey"
DESKS = "desks"
CUBICLE = "cubicle"
STORAGE = "storage"

# ---------------------------------------------------------------- office

def caster(p, tip, out):
    """A stem and two small wheels under one tip of the star base; out is the spoke's direction."""
    ux, uy = out
    p.box(BLACK, (tip[0], tip[1], 0.066), (0.03, 0.03, 0.04))
    for side in (-1, 1):
        rings = []
        for off in (0.006, 0.026):
            cx, cy = tip[0] - uy * side * off, tip[1] + ux * side * off
            rings.append([Vector((cx + ux * 0.033 * cos(pi * i / 4), cy + uy * 0.033 * cos(pi * i / 4), 0.033 + 0.033 * sin(pi * i / 4))) for i in range(8)])
        p.loft_rings(PALE, rings)


def office_chair(p):
    hub = (0.0, -0.02)
    for k in range(5):                                                # five-star base, a caster under each tip
        a = radians(-90 + 72 * k)
        ux, uy = cos(a), sin(a)
        tip = (hub[0] + ux * 0.30, hub[1] + uy * 0.30)
        tube(p, BLACK, [(hub[0], hub[1], 0.13), (tip[0], tip[1], 0.085)], 0.028, n=4, radii=[0.042, 0.024])
        caster(p, tip, (ux, uy))
    p.cyl(BLACK, (hub[0], hub[1], 0.135), 0.052, 0.075, n=8)
    p.cyl(BLACK, (hub[0], hub[1], 0.235), 0.040, 0.14, n=8)
    p.cyl(BLACK, (hub[0], hub[1], 0.355), 0.026, 0.12, n=8)
    pad(p, BLACK, (0, 0.0, 0.425), (0.26, 0.24, 0.05), c=0.05, e=0.012)
    seat = [(-0.19, -0.262), (0.19, -0.262), (0.235, -0.20), (0.235, 0.14), (0.19, 0.20), (-0.19, 0.20), (-0.235, 0.14), (-0.235, -0.20)]
    extrude(p, OFFICE, seat, "z", 0.445, 0.53, bevel=0.028)
    tube(p, BLACK, [(0, 0.08, 0.43), (0, 0.235, 0.45), (0, 0.262, 0.57), (0, 0.245, 0.76)], 0.028, n=4)
    # the back: waisted outline, wrapped a little round the sitter and leaning away towards the top
    rows = [(0.605, 0.155, 0.212), (0.665, 0.19, 0.195), (0.80, 0.185, 0.202), (0.99, 0.215, 0.238), (1.05, 0.20, 0.25), (1.072, 0.165, 0.256)]
    rings = []
    for z, w, y in rows:
        front = [(-w, y - 0.038), (-w * 0.5, y - 0.004), (0.0, y + 0.006), (w * 0.5, y - 0.004), (w, y - 0.038)]
        rear = [(w * 1.0, y - 0.008), (w * 0.5, y + 0.022), (0.0, y + 0.03), (-w * 0.5, y + 0.022), (-w * 1.0, y - 0.008)]
        rings.append([Vector((x, yy, z)) for x, yy in front + rear])
    p.loft_rings(OFFICE, rings)
    for sx in (-1, 1):                                                # loop arms with soft pads
        tube(p, BLACK, [(sx * 0.21, 0.05, 0.455), (sx * 0.285, 0.05, 0.47), (sx * 0.30, 0.04, 0.66)], 0.02, n=4)
        pad(p, PALE, (sx * 0.30, -0.015, 0.677), (0.068, 0.27, 0.04), c=0.022, e=0.012)


# ---------------------------------------------------------------- desks and tables

DRAWER_HEIGHTS = (0.1307, 0.355, 0.5793)


def _pedestal(p, body, front, pull, box):
    """Three drawers in a case under the right end of a desk."""
    for x in (0.357, 0.783):
        p.box(body, (x, -0.0075, 0.358), (0.018, 0.645, 0.67))
    p.box(body, (0.57, 0.306, 0.358), (0.41, 0.018, 0.67))
    p.box(body, (0.57, -0.01, 0.030), (0.41, 0.64, 0.016))
    for z, h in ((0.243, 0.018), (0.467, 0.018), (0.689, 0.014)):                        # the rails the drawer fronts close on
        p.box(body, (0.57, -0.32, z), (0.41, 0.02, h))
    for i, z in enumerate(DRAWER_HEIGHTS):
        for sx in (-1, 1):
            p.box(GALV, (0.57 + sx * 0.1935, -0.01, z - 0.04), (0.021, 0.60, 0.016))   # the case's runners
        with p.part(f"Drawer{i + 1}", pivot=(0.57, -0.33, z), kind="slide", axis="y", limit=-0.4):
            pad(p, front, (0.57, -0.339, z), (0.404, 0.018, 0.208), c=0.004, e=0)
            p.box(pull, (0.57, -0.357, z + 0.055), (0.15, 0.022, 0.024))
            p.box(box, (0.57, -0.055, z - 0.076), (0.36, 0.552, 0.01))
            for sx in (-1, 1):
                p.box(box, (0.57 + sx * 0.173, -0.055, z - 0.02), (0.012, 0.55, 0.104))
                p.box(GALV, (0.57 + sx * 0.181, -0.055, z - 0.04), (0.004, 0.55, 0.016))  # the drawer's half
            p.box(box, (0.57, 0.215, z - 0.02), (0.336, 0.012, 0.104))
        p.slot(f"Drawer{i + 1}", (0.57, -0.06, z - 0.071), (0.33, 0.53, 0.17), part=f"Drawer{i + 1}")


def desk_wood(p):
    """A wooden office desk: laminate top, a panel end, a modesty board and a drawer pedestal."""
    pad(p, LAMINATE, (0, 0, 0.721), (1.60, 0.75, 0.04), c=0.03, e=0.008)
    p.box(DARK, (0, 0, 0.697), (1.57, 0.71, 0.012))
    pad(p, DARK, (-0.74, 0.0, 0.346), (0.045, 0.66, 0.692), c=0.008, e=0)
    p.box(DARK, (-0.18, 0.28, 0.46), (1.07, 0.022, 0.36))
    for x in (0.37, 0.77):
        for y in (-0.29, 0.29):
            p.box(STEEL_GREY, (x, y, 0.012), (0.045, 0.045, 0.024))
    _pedestal(p, DARK, DARK, STEEL_GREY, STEEL_GREY)


def desk_steel(p):
    """An old steel tanker desk: rounded grey top with a black writing surface, tube legs, steel drawers."""
    pad(p, STEEL_GREY, (0, 0, 0.718), (1.60, 0.75, 0.046), c=0.07, e=0.014)
    pad(p, BLACK, (0, 0, 0.744 - 0.005), (1.46, 0.63, 0.008), c=0.05, e=0)
    p.box(GREY, (0, 0.0, 0.692), (1.52, 0.68, 0.016))
    for y in (-0.31, 0.31):
        p.box(GREY, (-0.73, y, 0.37), (0.06, 0.05, 0.65))
        p.box(BLACK, (-0.73, y, 0.025), (0.075, 0.065, 0.05))
        for x in (0.38, 0.76):
            p.box(BLACK, (x, y * 0.94, 0.013), (0.06, 0.06, 0.026))
    p.box(GREY, (-0.73, 0.0, 0.16), (0.04, 0.60, 0.04))
    p.box(GREY, (-0.18, 0.29, 0.45), (1.07, 0.02, 0.34))
    _pedestal(p, GREY, GREY, STEEL_GREY, GREY)


def desk_l(p):
    """A white corner desk on a black tube frame with a little hutch shelf."""
    top = [(-0.80, -0.95), (-0.20, -0.95), (-0.20, -0.36), (-0.09, -0.25), (0.80, -0.25), (0.80, 0.35), (-0.80, 0.35)]
    extrude(p, WHITE, top, "z", 0.700, 0.738, bevel=0.008)
    for x, y in ((-0.75, -0.89), (-0.25, -0.89), (0.75, -0.20), (0.75, 0.30), (-0.75, 0.30), (-0.25, -0.20)):
        p.box(IRON, (x, y, 0.351), (0.04, 0.04, 0.702))
    for a, b in (((-0.75, -0.89), (-0.75, 0.30)), ((-0.75, 0.30), (0.75, 0.30)), ((0.75, 0.30), (0.75, -0.20))):
        along = (Vector((b[0], b[1], 0)) - Vector((a[0], a[1], 0))).normalized() * 0.008      # end inside the posts, not on each other
        tube(p, IRON, [(a[0] + along.x, a[1] + along.y, 0.20), (b[0] - along.x, b[1] - along.y, 0.20)], 0.015, n=4)
    pad(p, WHITE, (0.0, 0.30, 0.45), (1.48, 0.02, 0.26), c=0.004, e=0)
    pad(p, WHITE, (0.30, 0.27, 0.62), (0.70, 0.14, 0.02), c=0.004, e=0)
    p.box(IRON, (0.30, 0.30, 0.66), (0.66, 0.03, 0.08))


def conference_table(p):
    """A boat-shaped meeting table on two drum pedestals with a cable slot."""
    xs = (-1.5, -1.0, -0.45, 0.0, 0.45, 1.0, 1.5)
    half = (0.44, 0.54, 0.595, 0.60, 0.595, 0.54, 0.44)
    edge = [(x, -w) for x, w in zip(xs, half)] + [(x, w) for x, w in zip(reversed(xs), reversed(half))]
    extrude(p, DARK, edge, "z", 0.685, 0.744, bevel=0.012)
    inner = [(x * 0.95, y * 0.86) for x, y in edge]
    extrude(p, LAMINATE, inner, "z", 0.743, 0.748)
    for sx in (-1, 1):
        props_lib.lathe(p, OFFICE, [(0.0, 0.34), (0.035, 0.34), (0.07, 0.15), (0.62, 0.12), (0.69, 0.25)], n=10, cx=sx * 0.90)
    p.box(DARK, (0, 0, 0.34), (1.70, 0.05, 0.30))
    pad(p, OFFICE, (0, 0, 0.7475), (0.50, 0.12, 0.005), c=0.03, e=0)


def filing_cabinet(p, a=0.0):
    """Four drawers, each with a label holder and a wide pull."""
    for sx in (-1, 1):
        p.box(GREY, (sx * 0.221, 0.0, 0.659), (0.018, 0.62, 1.318))
    p.box(GREY, (0, 0.299, 0.659), (0.426, 0.018, 1.316))
    pad(p, GREY, (0, 0.0, 1.311), (0.425, 0.62, 0.018), c=0.004, e=0)
    p.box(GREY, (0, 0.0, 0.012), (0.426, 0.61, 0.016))
    for z, h in ((0.022, 0.01), (0.3385, 0.019), (0.660, 0.019), (0.9814, 0.019), (1.298, 0.01)):   # rails between the drawers
        p.box(GREY, (0, -0.301, z), (0.426, 0.02, h))
    for k, z in enumerate((0.1778, 0.4992, 0.8207, 1.1422)):
        role = f"Drawer{k + 1}"
        for sx in (-1, 1):
            p.box(GALV, (sx * 0.2025, -0.008, z - 0.06), (0.019, 0.576, 0.016))       # the case's runners
        with p.part(role, pivot=(0, -0.31, z), kind="slide", axis="y", limit=-0.43, rest=-0.43 * ajar(role) * a):
            pad(p, STEEL_GREY, (0, -0.323, z), (0.418, 0.024, 0.304), c=0.004, e=0)
            p.box(GREY, (0, -0.344, z + 0.075), (0.18, 0.02, 0.028))
            p.box(GREY, (0, -0.3356, z + 0.012), (0.10, 0.003, 0.055))
            p.box(GREY, (0, -0.02, z - 0.118), (0.38, 0.59, 0.01))
            for sx in (-1, 1):
                p.box(GREY, (sx * 0.183, -0.02, z - 0.04), (0.012, 0.588, 0.15))
                p.box(GALV, (sx * 0.191, -0.02, z - 0.06), (0.004, 0.588, 0.016))     # the drawer's half
            p.box(GREY, (0, 0.27, z - 0.04), (0.356, 0.012, 0.15))
        p.slot(role, (0, -0.024, z - 0.113), (0.35, 0.57, 0.26), part=role)


# ---------------------------------------------------------------- the whiteboard, the bin

def whiteboard_stand(p):
    """A reversible board pivoting between two posts on castored T feet."""
    for sx in (-1, 1):
        x = sx * 0.596
        p.box(IRON, (x, 0.12, 0.085), (0.048, 0.60, 0.04))
        for y in (-0.165, 0.405):
            p.box(IRON, (x, y, 0.06), (0.018, 0.04, 0.03))
            p.cyl(IRON, (x, y, 0.035), 0.035, 0.03, n=8, axis="x")
        tube(p, GALV, [(x, 0.0, 0.10), (x, 0.0, 1.50)], 0.02, n=8)
        p.cyl(IRON, (sx * 0.593, 0.0, 1.42), 0.032, 0.054, n=8, axis="x")
    tube(p, GALV, [(-0.596, 0.0, 0.30), (0.596, 0.0, 0.30)], 0.016, n=6)
    pad(p, GALV, (0, 0, 1.40), (1.14, 0.03, 1.0), c=0.006, e=0)
    board = "label_white"
    p.box(board, (0, -0.018, 1.40), (1.08, 0.012, 0.94))
    p.box(board, (0, 0.018, 1.40), (1.08, 0.012, 0.94))
    for x, z, w, tilt in ((-0.28, 1.70, 0.36, 0), (-0.32, 1.58, 0.24, 0), (-0.24, 1.47, 0.40, 0), (-0.30, 1.14, 0.09, 0)):
        p.box(IRON, (x, -0.0244, z), (w, 0.002, 0.022), rot=(0, tilt, 0))
    for k, h in enumerate((0.12, 0.20, 0.30)):
        p.box(IRON, (0.18 + k * 0.10, -0.0244, 1.10 + h / 2), (0.06, 0.002, h))
    line = [(0.12, 1.34), (0.26, 1.50), (0.34, 1.44), (0.46, 1.68)]
    for k, (a, b) in enumerate(zip(line, line[1:])):
        stroke(p, IRON, a, b, -0.0245 - 0.0008 * (k % 2))
    p.box(GALV, (0, -0.05, 0.895), (0.90, 0.08, 0.022))
    for x in (-0.18, -0.02):
        p.box(IRON, (x, -0.055, 0.919), (0.12, 0.028, 0.028))
    p.box(IRON, (0, 0, 1.896), (0.30, 0.044, 0.02))           # the top clip, proud of the frame front and back


def wastebasket(p):
    """A wire mesh bin with a rolled rim, crumpled paper heaped in it."""
    n = 14
    props_lib.lathe(p, IRON, [(0.0, 0.11), (0.022, 0.118)], n=n)
    for k in range(n):
        a, b = 2 * pi * k / n, 2 * pi * (k + 1.5) / n
        tube(p, IRON, [(0.112 * cos(a), 0.112 * sin(a), 0.012), (0.148 * cos(b), 0.148 * sin(b), 0.345)], 0.006, n=3)
    for r, z, colour, thick in ((0.150, 0.352, BLACK, 0.008), (0.130, 0.175, GALV, 0.0065)):
        tube(p, colour, [(r * cos(2 * pi * k / n), r * sin(2 * pi * k / n), z) for k in range(n + 1)], thick, n=6)
    props_lib.lathe(p, BLACK, [(0.015, 0.095), (0.06, 0.10)], n=n)
    for x, y, z, r in ((-0.03, 0.02, 0.105, 0.072), (0.05, -0.02, 0.19, 0.075), (-0.035, -0.035, 0.26, 0.066), (0.02, 0.035, 0.31, 0.055)):
        props_lib.ball(p, "paper", (x, y, z), r, n=6, rings=3)


# ---------------------------------------------------------------- the cubicle kit

def _panel(p, cx, cy, length, h, along="x", glass=False, feet=True):
    """One partition: a framed fabric panel on two blade feet. along is the axis its length runs on."""
    def box(colour, u, v, z, lu, lv, lz):
        centre = (cx + u, cy + v, z) if along == "x" else (cx + v, cy + u, z)
        size = (lu, lv, lz) if along == "x" else (lv, lu, lz)
        p.box(colour, centre, size)
    for s in (-1, 1):
        box(OFFICE, s * (length - 0.05) / 2, 0, h / 2, 0.05, 0.062, h)
    top = h - 0.027
    box(OFFICE, 0, 0, top, length - 0.094, 0.07, 0.052)
    box(OFFICE, 0, 0, 0.12, length - 0.094, 0.062, 0.08)
    fabric_top = 1.10 if glass else h - 0.046
    box(STEEL_GREY, 0, 0, (0.155 + fabric_top) / 2, length - 0.094, 0.044, fabric_top - 0.155)
    if glass:
        box(OFFICE, 0, 0, fabric_top + 0.02, length - 0.094, 0.062, 0.045)
        box("clear_glass", 0, 0, (fabric_top + 0.04 + top - 0.02) / 2, length - 0.094, 0.012, top - fabric_top - 0.055)
        box(OFFICE, 0, 0, (fabric_top + top) / 2, 0.028, 0.05, top - fabric_top)
    if feet:
        for s in (-1, 1):
            u = s * (length / 2 - 0.20)
            box(OFFICE, u, 0, 0.012, 0.06, 0.34, 0.024)
            box(OFFICE, u, 0, 0.052, 0.04, 0.09, 0.065)


def panel_low(p):
    _panel(p, 0, 0, 1.5, 1.2)


def panel_high(p):
    _panel(p, 0, 0, 1.5, 1.6)


def panel_glass(p):
    _panel(p, 0, 0, 1.5, 1.6, glass=True)


def worksurface_corner(p):
    """The L-shaped top that hangs on the panels, with its edge band and two cantilever brackets."""
    top = [(-0.75, -0.85), (-0.10, -0.85), (-0.10, -0.07), (0.04, 0.07), (0.75, 0.07), (0.75, 0.70), (-0.75, 0.70)]
    extrude(p, LAMINATE, top, "z", 0.722, 0.751, bevel=0.006)
    for a, b in zip(top[:5], top[1:5]):                                           # the dark edge band along the open sides
        tube(p, DARK, [(a[0], a[1], 0.714), (b[0], b[1], 0.714)], 0.012, n=4)
    p.box(IRON, (0, 0.67, 0.700), (1.44, 0.05, 0.045))                              # the rail that hangs on the panels
    p.box(IRON, (-0.72, -0.09, 0.700), (0.05, 1.46, 0.045))
    for x, y, sx, sy in ((0.60, 0.70, 0.0, -0.45), (-0.75, -0.65, 0.45, 0.0)):
        p.box(IRON, (x, y - (0.012 if sy else 0), 0.678), (0.03 if sy else 0.024, 0.024 if sy else 0.03, 0.066))
        tube(p, IRON, [(x, y - (0.012 if sy else 0), 0.655), (x + sx * 0.8, y + sy * 0.8, 0.708)], 0.010, n=4)


def _bin_case(p):
    for sx in (-1, 1):
        pad(p, STEEL_GREY, (sx * 0.732, -0.18, 0.0), (0.036, 0.36, 0.40), c=0.006, e=0)
    p.box(STEEL_GREY, (0, -0.181, 0.181), (1.43, 0.358, 0.028))
    p.box(OFFICE, (0, -0.178, -0.182), (1.43, 0.35, 0.022))
    p.box(OFFICE, (0, -0.012, 0.0), (1.43, 0.018, 0.35))              # its back clear of the top board's


def overhead_bin(p, a=0.0):
    """A cabinet under the top of a panel: its flap lifts out and up."""
    _bin_case(p)
    for x in (-0.55, 0.55):
        flap_hinge(p, GALV, -0.36, 0.195, x, 0)
    with p.part("Door", pivot=(0, -0.36, 0.195), kind="hinge", axis="x", limit=-100, rest=-100 * ajar("Door") * a):
        for x in (-0.55, 0.55):
            flap_hinge(p, GALV, -0.36, 0.195, x, 1)
        p.box(STEEL_GREY, (0, -0.369, 0.002), (1.44, 0.018, 0.386))
        p.box(OFFICE, (0, -0.388, -0.14), (0.42, 0.02, 0.028))
    for sx in (-1, 1):
        p.box(OFFICE, (sx * 0.55, -0.012, -0.19), (0.05, 0.02, 0.02))
    p.slot("Inside", (0, -0.19, -0.17), (1.40, 0.32, 0.32))


def cubicle_pod(p):
    """A furnished cubicle: high panels on three sides, the corner top, a shut overhead bin, a drawer stack and a screen."""
    for x in (-0.75, 0.75):
        _panel(p, x, 0.75, 1.5, 1.6, feet=False)
    for x in (-1.53, 1.53):
        _panel(p, x, 0.031, 1.50, 1.597, along="y", feet=False)
    for x, y in ((-1.53, 0.75), (1.53, 0.75), (0.0, 0.75)):
        p.box(OFFICE, (x, y, 0.797), (0.075, 0.075, 1.594))
    for x, y in ((-0.75, 0.75), (0.75, 0.75)):
        p.box(OFFICE, (x, y, 0.045), (0.05, 0.34, 0.09))
    for x in (-1.53, 1.53):
        for y in (-0.55, 0.50):
            p.box(OFFICE, (x, y, 0.045), (0.28, 0.05, 0.09))
    top = [(-1.49, -0.76), (-0.85, -0.76), (-0.85, 0.03), (-0.71, 0.17), (1.49, 0.17), (1.49, 0.72), (-1.49, 0.72)]
    extrude(p, LAMINATE, top, "z", 0.722, 0.75, bevel=0.006)
    extrude(p, DARK, [(x * 0.99, y * 0.99) for x, y in top], "z", 0.700, 0.723)
    for x, y in ((-1.44, -0.71), (-0.90, -0.71), (1.44, 0.22)):
        p.box(OFFICE, (x, y, 0.355), (0.045, 0.045, 0.70))
    pad(p, STEEL_GREY, (1.16, 0.45, 0.37), (0.45, 0.50, 0.66), c=0.01, e=0.006)              # the drawer stack
    for z in (0.20, 0.41, 0.59):
        p.box(OFFICE, (1.16, 0.193, z), (0.41, 0.014, 0.17 if z < 0.55 else 0.14))
        p.box(STEEL_GREY, (1.16, 0.182, z + 0.03), (0.13, 0.012, 0.022))
    for sx in (-1, 1):
        p.box(STEEL_GREY, (sx * 0.62, 0.55, 1.34), (0.03, 0.36, 0.36))
    p.box(STEEL_GREY, (0, 0.55, 1.507), (1.22, 0.36, 0.026))
    p.box(STEEL_GREY, (0, 0.55, 1.173), (1.22, 0.36, 0.026))
    p.box(STEEL_GREY, (0, 0.38, 1.34), (1.212, 0.018, 0.315))
    p.box(OFFICE, (0, 0.364, 1.22), (0.38, 0.018, 0.026))
    pad(p, OFFICE, (0.05, 0.56, 0.99), (0.52, 0.03, 0.31), c=0.006, e=0)                        # a screen and a keyboard
    p.box(OFFICE, (0.05, 0.58, 0.80), (0.05, 0.03, 0.12))
    p.box(OFFICE, (0.05, 0.56, 0.757), (0.20, 0.16, 0.016))
    pad(p, OFFICE, (0.05, 0.32, 0.759), (0.44, 0.15, 0.022), c=0.02, e=0)


OFFICE_PIECES = [(DESKS, "Desk_Wood", "GO_Desk_Wood_01", desk_wood), (DESKS, "Desk_Steel", "GO_Desk_Steel_01", desk_steel),
                 (DESKS, "Desk_L", "GO_Desk_L_01", desk_l), (DESKS, "ConferenceTable", "GO_ConferenceTable_01", conference_table),
                 ("seating", "Chair_Office", "GO_Chair_Office_01", office_chair), (CUBICLE, "Panel_Low", "GO_Cubicle_Panel_Low_01", panel_low),
                 (CUBICLE, "Panel_High", "GO_Cubicle_Panel_High_01", panel_high),
                 (CUBICLE, "Panel_Glass", "GO_Cubicle_Panel_Glass_01", panel_glass),
                 (CUBICLE, "Worksurface_Corner", "GO_Cubicle_Worksurface_01", worksurface_corner),
                 (CUBICLE, "OverheadBin", "GO_Cubicle_OverheadBin_01", overhead_bin), (CUBICLE, "Pod", "GO_Cubicle_Pod_01", cubicle_pod),
                 (STORAGE, "FilingCabinet", "GO_FilingCabinet_01", filing_cabinet),
                 (STORAGE, "Whiteboard_Stand", "GO_Whiteboard_Stand_01", whiteboard_stand),
                 (STORAGE, "Wastebasket", "GO_Wastebasket_01", wastebasket)]
