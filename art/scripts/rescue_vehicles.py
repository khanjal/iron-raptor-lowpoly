"""The US ambulances (Type I, II, III) and the pumper.

Run:  blender --python art/scripts/rescue_vehicles.py
Sizes, parts and the lamps' colours are in docs/assets/briefs/fire-ems.md; the shared pieces are in rescue_parts.py.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import engines
import fresh_build
import fresh_vehicles as fv
import props_lib
import rescue_parts as rp

# red stripes, a layout for each type, so that they are told apart: (low, high) of each band
STRIPES = {"I": [(1.02, 1.26)], "II": [(0.82, 0.99), (1.03, 1.09)], "III": [(1.02, 1.09), (1.18, 1.25)]}


def paint_of(kind):
    body, stripe, ink = rp.US["ambulance_paint"]["red"]
    return body, [(lo, hi, stripe) for lo, hi in STRIPES[kind]], ink


# ----- ambulances' patient room --------------------------------------------------------------------------------------------------
def stretcher(p, x, y0, floor):
    """A wheeled cot, 1.9 long: crossed legs on castors, frame, mattress, pillow and two straps."""
    top = floor + 0.55
    for y in (y0 + 0.3, y0 + 1.45):
        for dx in (-0.23, 0.23):
            fv._rod(p, fv.TRIM, (x + dx, y - 0.12, floor + 0.08), (x + dx, y + 0.12, top), 0.035)
            fv._rod(p, fv.TRIM, (x + dx, y + 0.12, floor + 0.08), (x + dx, y - 0.12, top), 0.035)
            for end in (-0.12, 0.12):
                p.cyl(fv.BLK, (x + dx, y + end, floor + 0.043), 0.05, 0.045, n=4, axis="x")
    fv.span(p, fv.TRIM, x - 0.28, x + 0.28, y0, y0 + 1.9, top - 0.02, top + 0.035)
    fv.span(p, fv.BODY_BLUE, x - 0.26, x + 0.26, y0 + 0.04, y0 + 1.86, top + 0.03, top + 0.12)
    fv.span(p, fv.WHITE, x - 0.2, x + 0.2, y0 + 0.08, y0 + 0.42, top + 0.115, top + 0.2)
    for y in (y0 + 0.8, y0 + 1.4):
        fv.span(p, fv.BLK, x - 0.268, x + 0.268, y - 0.03, y + 0.03, top + 0.06, top + 0.128)
    for s in (-1, 1):
        fv._rod(p, fv.TRIM, (x + s * 0.29, y0 + 0.55, top + 0.17), (x + s * 0.29, y0 + 1.25, top + 0.17), 0.022)
        for y in (y0 + 0.55, y0 + 1.25):
            fv._rod(p, fv.TRIM, (x + s * 0.29, y, top), (x + s * 0.29, y, top + 0.17), 0.022)
    fv.mark(p, "slots", "Stretcher_1", (x, y0 + 0.95, round(top + 0.13, 3)), (0.55, 1.85, 0.5))


def cabinets(p, floor, back, y0, y1, z_top):
    """Along the driver's side: a counter of drawers and over it cupboards with two doors that open."""
    face = back - 0.3
    z_counter = floor + 0.75
    fv.span(p, fv.CABIN, face, back + 0.001, y0, y1, floor - 0.002, z_counter)
    fv.span(p, fv.TRIM, face - 0.02, back + 0.002, y0 - 0.01, y1 + 0.01, z_counter - 0.002, z_counter + 0.025)
    n = max(2, int((y1 - y0) / 0.5))
    for k in range(n):
        y = y0 + (y1 - y0) * (k + 0.5) / n
        for h in (0.1, 0.32, 0.54):
            fv.span(p, fv.TRIM, face - 0.022, face + 0.001, y - 0.07, y + 0.07, floor + h + 0.11, floor + h + 0.135)
    za, zb = floor + 1.25, z_top - 0.12
    for z0, z1 in ((za - 0.02, za), (zb, zb + 0.02)):
        fv.span(p, fv.CABIN, face, back, y0 - 0.02, y1 + 0.02, z0, z1)
    for y in (y0 - 0.02, y1):
        fv.span(p, fv.CABIN, face, back, y, y + 0.02, za - 0.001, zb + 0.001)
    fv.span(p, fv.DARK, back - 0.012, back, y0, y1, za, zb)
    fv.span(p, fv.TRIM, face + 0.02, back - 0.011, y0, y1, (za + zb) / 2, (za + zb) / 2 + 0.015)
    hx, radius = face - fv.GAP - 0.012, 0.012
    for n, (hy, way) in enumerate(((y0, 1), (y1, -1)), 1):
        role, pivot = f"CabinetDoor_{n}", (hx, hy, (za + zb) / 2)
        with p.part(role, pivot=pivot, kind=fv.HINGE, axis="z", limit=95.0 * way):
            fv.hinge(p, role, "z", pivot, radius, zb - za, (-0.12, 0.12), fv.CABIN, sides=6)
            far = hy + way * ((y1 - y0) / 2 - 0.003)
            fv.span(p, fv.CABIN, hx - radius, hx + radius, hy, far, za + 0.003, zb - 0.003)
            fv.span(p, fv.TRIM, hx - radius - 0.014, hx - radius + 0.001, far - way * 0.09, far - way * 0.05, za + 0.12, za + 0.28)
    fv.mark(p, fv.CARGO, "Cargo_9", (face + 0.15, (y0 + y1) / 2, za), (0.24, y1 - y0 - 0.1, 0.24))


def bench(p, floor, back, y0, y1, z_top):
    """The attendants' bench on the kerb side, facing the stretcher, with back pads, belts and a grab rail."""
    hip = floor + fv.SEAT_DROP
    seat = hip - fv.CUSHION_DROP
    face = back - 0.42
    fv.span(p, fv.CABIN, -back - 0.001, -face - 0.08, y0 + 0.02, y1 - 0.02, floor - 0.002, seat - 0.1)
    fv.span(p, fv.CUSHION, -back, -face, y0, y1, seat - 0.11, seat)
    fv.span(p, fv.CUSHION, -back - 0.002, -back + 0.075, y0, y1, seat - 0.002, hip + 0.5)
    for n, y in ((3, y0 + 0.35), (4, y1 - 0.35)):
        fv.span(p, fv.CUSHION, -back - 0.001, -back + 0.08, y - 0.13, y + 0.13, hip + 0.49, hip + 0.82)
        fv.seat_mark(p, n, (-back + 0.2, y, hip), facing=90)
        fv.lap_strap(p, -back + 0.06, -face - 0.02, y + 0.09, y + 0.125, seat + 0.001)
        fv.span(p, fv.BLK, -face - 0.14, -face - 0.08, y - 0.13, y - 0.09, seat - 0.002, seat + 0.022)
    fv._rod(p, fv.TRIM, (-0.16, y0, z_top - 0.06), (-0.16, y1, z_top - 0.06), 0.035)
    for y in (y0 + 0.02, y1 - 0.02):
        fv._rod(p, fv.TRIM, (-0.16, y, z_top - 0.06), (-0.16, y, z_top + 0.002), 0.03)


def interior_trim(p, floor, half, y0, y1, z_top):
    fv.span(p, fv.FLOOR, -half, half, y0, y1, floor - 0.05, floor)
    for x in (-0.3, 0.3):
        fv.span(p, "linen", x - 0.11, x + 0.11, y0 + 0.4, y1 - 0.4, z_top - 0.02, z_top + 0.001)
    fv.span(p, fv.TRIM, 0.06, 0.1, y0 + 0.3, y0 + 2.3, floor - 0.001, floor + 0.012)     # the cot's floor track


def rear_doors(p, hw, y1, floor, z_top, body, stripes, half, win=None):
    """Two doors across the back with a window each, hinged at the corners."""
    z0 = floor - 0.02
    win = win or (floor + 0.85, floor + 1.38)
    fv.span(p, body, -half - fv.GAP, half + fv.GAP, y1 - rp.WALL + 0.001, y1 - 0.002, z0 - 0.061, z0 - 0.003)        # the sill
    for s, side in ((1, "L"), (-1, "R")):
        for lo, hi, colour in rp.bands(z0 - 0.06, z_top + 0.001, stripes, body):             # the corner posts
            rp.faced(p, colour, body, (s * (half + fv.GAP), s * hw), (y1 - rp.WALL, y1), (lo, hi))
        fv.span(p, fv.BLK, s * (half - 0.022), s * (half + 0.02), y1 - rp.SKIN - 0.012, y1 - rp.SKIN - 0.002, z0, z_top)
        role, pivot = f"RearDoor_{side}", (s * (half + 0.004), y1 + 0.014, (z0 + z_top) / 2)
        with p.part(role, pivot=pivot, kind=fv.HINGE, axis="z", limit=-100.0 * s):
            fv.hinge(p, role, "z", pivot, 0.014, z_top - z0 - 0.1, (-0.55, 0.0, 0.55), body, sides=6)
            if s > 0:                                                  # the seal behind where the doors meet rides on this one
                fv.span(p, fv.BLK, -0.014, 0.014, y1 - rp.SKIN - 0.012, y1 - rp.SKIN - 0.001, z0 + 0.025, z_top - 0.025)
            for lo, hi, colour in rp.bands(z0, z_top - fv.GAP, stripes, body):
                for a, b in [(a, b) for a, b in ((lo, min(hi, win[0])), (max(lo, win[1]), hi)) if b > a]:
                    rp.faced(p, colour, body, (s * 0.0015, s * half), (y1 - rp.SKIN, y1), (a, b))
            for x0, x1 in ((0.0015, 0.16), (half - 0.14, half)):
                fv.span(p, body, s * x0, s * x1, y1 - rp.SKIN, y1, *win)
            quad = [(s * x, y1 - 0.012, z) for x, z in ((0.16, win[0]), (half - 0.14, win[0]), (half - 0.14, win[1]), (0.16, win[1]))]
            fv.frame(p, fv.BLK, quad, 0.03)
            p.poly(fv.GLASS, quad, facing=(0, 1, 0))
            fv.span(p, fv.TRIM, s * 0.05, s * 0.09, y1 - 0.002, y1 + 0.028, floor + 0.55, floor + 0.75)
    for z0_, z1_ in ((z_top - 0.022, z_top + 0.02), (z0 - 0.02, z0 + 0.022)):
        fv.span(p, fv.BLK, -half, half, y1 - rp.SKIN - 0.012, y1 - rp.SKIN - 0.002, z0_, z1_)


MODULE = (0.50, 1.0, 2.32)          # the box: skirt's foot, where the wall starts, where the word's panel starts


def _module_side(p, s, hw, y0, y1, floor, z_top, paint, rear_y, r, lockers):
    """One side wall of the box, with its openings, the word and the wheel arch."""
    body, stripes, ink = paint_of(paint)
    word = rp.US["words"]["ambulance"]
    zb, split, z_word = MODULE
    side_door = (y0 + 0.14, y0 + 0.94)
    holes = [(a, b, c, d) for side, a, b, c, d, *_ in lockers if side == s]
    if s < 0:
        holes.append((*side_door, floor - 0.02, z_word - 0.04))
    low_holes = [(a, b) for a, b, c, _ in holes if c < split]
    cuts = [y0] + [v for a, b in sorted(low_holes) for v in (a, b)] + [y1]
    for a, b in zip(cuts[::2], cuts[1::2]):
        if b - a > 0.001:
            arches = [(rear_y, r)] if a < rear_y < b else []
            rp.skirt(p, s, hw, a, b, zb, split, body, arches)
    for a, b, c, _ in holes:
        if c < split:
            fv.span(p, body, s * (hw - rp.WALL), s * hw, a, b, zb, c)
    rp.wall(p, s, hw, y0, y1, split, z_word, body, holes, stripes)
    rp.panel(p, body, "+x" if s > 0 else "-x", s * hw, y0, y1, z_word, z_top, text=word, ink=ink, h=0.24, foot=z_word + 0.03)
    rp.arch_trim(p, s, hw, hw - 0.68, rear_y, r, zb)


def _module_lamps(p, hw, y0, y1, z_top):
    # lamps: upper corners front, sides and rear, the clear one in front and the amber behind
    z = z_top - 0.12
    for s in (-1, 1):
        rp.lamp_box(p, "main", (s * (hw - 0.22), y0 - 0.02, z + 0.02), (0.26, 0.045, 0.14))
        rp.lamp_box(p, "main", (s * (hw - 0.22), y1 + 0.02, z_top - 0.09), (0.26, 0.045, 0.14), rear=True)
        for y in (y0 + 0.24, y1 - 0.24):
            rp.lamp_box(p, "main", (s * (hw + 0.02), y, z), (0.045, 0.26, 0.14))
    rp.lamp_box(p, "front_centre", (0.0, y0 - 0.02, z + 0.02), (0.26, 0.045, 0.14))
    rp.lamp_box(p, "rear_centre", (0.0, y1 + 0.02, z_top - 0.09), (0.26, 0.045, 0.14), rear=True)


def module(p, hw, y0, y1, floor, z_top, paint, rear_y, r, lockers):
    """The box of a Type I or III ambulance: a room one walks into, with its side door on the kerb side, rear doors and lockers."""
    body, stripes, ink = paint_of(paint)
    word = rp.US["words"]["ambulance"]
    z_word = MODULE[2]
    side_door = (y0 + 0.14, y0 + 0.94)
    for s in (-1, 1):
        _module_side(p, s, hw, y0, y1, floor, z_top, paint, rear_y, r, lockers)
    for n, (s, a, b, c, d, role) in enumerate(lockers, 1):
        rp.compartment(p, role, s, hw, a, b, c, d, body, f"Cargo_{n}", stripes)
    rp.flush_door(p, "SideDoor", -1, hw, *side_door, floor - 0.02, z_word - 0.04, body, stripes, window=(floor + 0.95, floor + 1.4))
    for z, x in ((floor - 0.27, hw - 0.04), (0.33, hw)):                              # the steps under the side door
        fv.span(p, fv.TRIM, -x, -(hw - 0.34), side_door[0] + 0.02, side_door[1] - 0.02, z - 0.035, z)
    for y in (side_door[0] + 0.01, side_door[1] - 0.04):
        fv.span(p, fv.DARK, -(hw - 0.3), -(hw - 0.33), y, y + 0.03, 0.30, floor)
        fv.span(p, fv.DARK, -(hw - 0.31), -0.42, y, y + 0.03, 0.40, 0.46)
    for lo, hi, colour in rp.bands(floor - 0.08, z_top, stripes, body):               # the front wall
        rp.faced(p, colour, body, (-hw + rp.WALL - 0.001, hw - rp.WALL + 0.001), (y0 + rp.WALL, y0 + 0.001), (lo, hi))
    half = hw - 0.22
    rear_doors(p, hw, y1, floor, z_word - 0.04, body, stripes, half)
    fv.span(p, body, -hw, hw, y1 - rp.WALL, y1 - 0.001, floor - 0.2, floor - 0.08)
    rp.panel(p, body, "+y", y1, -hw, hw, z_word - 0.04, z_top, text=word, ink=ink, h=0.15, foot=z_word - 0.01)
    rp.roof(p, body, [(y0 - 0.001, hw, z_top, z_top + 0.075), (y1 + 0.001, hw, z_top, z_top + 0.075)])
    fv.span(p, fv.TRIM, -0.3, 0.3, y0 + 1.6, y0 + 2.2, z_top + 0.08, z_top + 0.16)          # the air unit
    inside = hw - 0.36
    interior_trim(p, floor, hw - rp.WALL, y0 + rp.WALL - 0.001, y1 - rp.WALL + 0.001, z_top)
    stretcher(p, 0.1, y0 + 1.15, floor)
    cabinets(p, floor, inside, y0 + 0.95, y1 - 0.9, z_top)
    bench(p, floor, inside, y0 + 1.1, y1 - 0.9, z_top)
    fv.FACTS[p.name][fv.CEILING] = z_top
    _module_lamps(p, hw, y0, y1, z_top)


def face_lamps(p, hw, y_nose, z_grille, z_fender):
    """The grille pair and the sideways intersection pair on the front wings."""
    for s in (-1, 1):
        rp.lamp_box(p, "main", (s * 0.33, y_nose - 0.05, z_grille), (0.17, 0.035, 0.085))
        rp.lamp_box(p, "main", (s * (hw + 0.012), y_nose + 0.2, z_fender), (0.04, 0.17, 0.09))


def truck_ambulance(p, paint, cab_hw, box_hw, y_nose, y_cowl, y_cab, box, rear_y, lockers, r=0.43):
    """A chassis-cab with a box behind it (Types I and III)."""
    body, stripes, ink = paint_of(paint)
    front_y = y_cowl - (r + rp.ARCH_GAP) - 0.015
    rp.wheels(p, [(front_y, r, cab_hw), (rear_y, r, box_hw)], 0.27, dual=(1,), n=10)
    floor, zb = 0.72, 0.55
    rp.frame_rails(p, y_nose + 0.1, box[1] - 0.05, 0.36, 0.52)
    rp.nose(p, body, cab_hw, y_nose, y_cowl, 1.40, 1.50, 0.66, front_y, r, zb, stripes, word=rp.US["words"]["ambulance"], ink=ink)
    rp.cab(p, body, cab_hw, y_cowl, y_cab, floor, 1.50, 2.16, stripes)
    for s in (-1, 1):
        rp.step(p, s, cab_hw, max(y_cowl + 0.06, front_y + r + 0.08), y_cab - 0.05, 0.48)
    module(p, box_hw, *box, 0.78, 2.68, paint, rear_y, r, lockers)
    fv.span(p, fv.TYRE, -(cab_hw - 0.05), cab_hw - 0.05, y_cab - 0.02, box[0] + 0.02, 0.9, 2.265)          # the boot between cab and box
    fv.span(p, fv.DARK, -0.44, 0.44, y_cab - 0.1, box[0] + 0.3, 0.50, 0.76)          # the body's mounts on the frame
    for y in (rear_y - 0.9, box[1] - 0.45):
        fv.span(p, fv.DARK, -0.6, 0.6, y - 0.05, y + 0.05, 0.50, 0.735)
    rp.tank(p, 1, box_hw - 0.3, box[0] + 0.15, rear_y - r - 0.2, 0.36, 0.17)
    fv.span(p, fv.DARK, -(box_hw - 0.08), -0.42, box[0] + 1.05, rear_y - r - 0.2, 0.25, 0.50)    # the battery box
    rp.rear_step(p, box_hw, box[1], box[1] - 0.1, 0.38, 0.522)          # below the sill
    face_lamps(p, cab_hw, y_nose, 0.98, 1.31)
    fv.driveline(p, y_cowl + 0.2, rear_y - 0.3, rear_y, 0.34, r)


def type_i(name="GV_Ambulance_TypeI_01"):
    p = props_lib.Prop(name)
    y1 = 3.35
    box = (-0.55, y1)
    lockers = [(1, -0.43, 0.32, 0.62, 2.22, "Locker_1"), (1, 1.25, 2.05, 1.10, 2.22, "Locker_2"),
               (1, 2.55, 3.23, 0.62, 2.22, "Locker_3"), (-1, 2.55, 3.23, 0.62, 2.22, "Locker_4")]
    truck_ambulance(p, "I", 1.03, 1.22, -3.30, -1.90, -0.66, box, 1.65, lockers)
    return p


def type_iii(name="GV_Ambulance_TypeIII_01"):
    p = props_lib.Prop(name)
    box = (-0.90, 3.50)
    lockers = [(1, -0.78, -0.02, 0.62, 2.22, "Locker_1"), (1, 1.30, 2.10, 1.10, 2.22, "Locker_2"),
               (1, 2.70, 3.38, 0.62, 2.22, "Locker_3"), (-1, 2.70, 3.38, 0.62, 2.22, "Locker_4")]
    truck_ambulance(p, "III", 1.01, 1.22, -3.45, -2.25, -1.01, box, 1.80, lockers, r=0.40)
    body, _, _ = paint_of("III")
    rp.roof(p, body, [(-1.75, 0.8, 2.26, 2.34), (-1.3, 0.94, 2.26, 2.40), (-0.89, 0.96, 2.26, 2.44)])     # the cap into the box, under its lamps
    return p


VAN = (2.45, 1.98)          # the van's roof and the foot of its word's panel


def _van_side(p, s, hw, r, floor, rear_y, y_cab, y1, side_door, stripes):
    """One side wall of the van."""
    body, _, ink = paint_of("II")
    word = rp.US["words"]["ambulance"]
    z_top, z_word = VAN
    holes = [(*side_door, floor - 0.02, z_word - 0.04)] if s < 0 else []
    for a, b in ([(y_cab, side_door[0]), (side_door[1], y1)] if s < 0 else [(y_cab, y1)]):
        rp.skirt(p, s, hw, a, b, 0.44, stripes[0][0], body, [(rear_y, r)] if a < rear_y < b else [])
    if s < 0:
        fv.span(p, body, -(hw - rp.WALL), -hw, *side_door, 0.44, floor - 0.02)
    rp.wall(p, s, hw, y_cab, y1, stripes[0][0], z_word, body, holes, stripes)
    rp.panel(p, body, "+x" if s > 0 else "-x", s * hw, y_cab, y1, z_word, z_top, text=word, ink=ink, h=0.23,
             middle=1.2, foot=z_word + 0.11)
    rp.arch_trim(p, s, hw, hw - 0.38, rear_y, r, 0.44)


def type_ii(name="GV_Ambulance_TypeII_01"):
    """A high-roof van: cab and patient room in one body."""
    p = props_lib.Prop(name)
    body, stripes, ink = paint_of("II")
    word = rp.US["words"]["ambulance"]
    hw, r, floor = 1.02, 0.37, 0.62
    y_nose, y_cowl, y_cab, y1, rear_y = -2.95, -1.95, -0.62, 3.05, 1.95
    z_top, z_word = VAN
    rp.wheels(p, [(-2.42, r, hw), (rear_y, r, hw)], 0.24)
    rp.frame_rails(p, y_nose + 0.1, y1 - 0.05, 0.30, 0.44, half=0.4)
    rp.nose(p, body, hw, y_nose, y_cowl, 1.24, 1.38, 0.58, -2.42, r, 0.44, stripes, word=word, ink=ink)
    rp.cab(p, body, hw, y_cowl, y_cab, 0.55, 1.38, 2.16, stripes, upright=True)
    for s in (-1, 1):
        rp.step(p, s, hw, y_cowl + 0.06, y_cab - 0.06, 0.38, frame_x=0.38)
    side_door = (-0.45, 0.55)
    for s in (-1, 1):
        _van_side(p, s, hw, r, floor, rear_y, y_cab, y1, side_door, stripes)
    rp.flush_door(p, "SideDoor", -1, hw, *side_door, floor - 0.02, z_word - 0.04, body, stripes, window=(1.4, 1.82))
    rear_doors(p, hw, y1, floor, z_word - 0.04, body, stripes, hw - 0.12, win=(floor + 0.76, floor + 1.18))
    fv.span(p, body, -hw, hw, y1 - rp.WALL, y1 - 0.001, 0.40, floor - 0.08)
    rp.panel(p, body, "+y", y1, -hw, hw, z_word - 0.04, z_top, text=word, ink=ink, h=0.15, foot=z_word + 0.0)
    rp.roof(p, body, [(y_cab - 0.55, hw - 0.03, 2.24, 2.30), (y_cab + 0.05, hw, z_top - 0.002, z_top + 0.14),
                      (y1 + 0.001, hw, z_top - 0.002, z_top + 0.14)])
    for s in (-1, 1):                                       # the raised roof's cheeks: from the cab roof up to the underside of its slope
        ends = [[(s * x, y, z) for x, z in ((hw - rp.WALL, 2.17), (wide, 2.17), (wide, top), (hw - rp.WALL, top))]
                for y, wide, top in ((y_cab - 0.55, hw - 0.031, 2.242), (y_cab + 0.05, hw - 0.001, z_top - 0.001))]
        fv.hexa(p, body, *ends)
    fv.span(p, body, -hw, hw, y_cab - 0.01, y_cab + 0.04, 2.20, z_top + 0.001)
    interior_trim(p, floor, hw - rp.WALL, y_cab - 0.02, y1 - rp.WALL + 0.001, z_top)
    stretcher(p, 0.12, 0.75, floor)
    cabinets(p, floor, hw - rp.WALL, 0.0, 2.3, z_top)
    bench(p, floor, hw - rp.WALL, 0.75, rear_y - r - 0.2 + 0.9, z_top)
    fv.FACTS[name][fv.CEILING] = z_top
    rp.tank(p, 1, hw - 0.26, -0.45, rear_y - r - 0.25, 0.31, 0.14, frame_x=0.38)
    rp.rear_step(p, hw, y1, y1 - 0.1, 0.30, 0.42, deep=0.22)
    fv.driveline(p, y_cowl + 0.2, rear_y - 0.3, rear_y, 0.28, r)
    for s in (-1, 1):
        rp.lamp_box(p, "main", (s * (hw - 0.3), y_cab + 0.2, z_top + 0.2), (0.3, 0.05, 0.12))       # on the raised roof
        rp.lamp_box(p, "main", (s * (hw - 0.24), y1 + 0.02, 2.30), (0.24, 0.045, 0.13), rear=True)
        for y in (-0.3, y1 - 0.25):
            rp.lamp_box(p, "main", (s * (hw + 0.012), y, 2.36), (0.045, 0.26, 0.13))
    rp.lamp_box(p, "front_centre", (0.0, y_cab + 0.2, z_top + 0.2), (0.26, 0.05, 0.12))
    rp.lamp_box(p, "rear_centre", (0.0, y1 + 0.02, 2.32), (0.24, 0.045, 0.11), rear=True)
    face_lamps(p, hw, y_nose, 0.84, 1.15)
    return p


BUILDERS = {"GV_Ambulance_TypeI_01": type_i, "GV_Ambulance_TypeII_01": type_ii, "GV_Ambulance_TypeIII_01": type_iii}


if __name__ == "__main__":
    import rescue_pumper
    fresh_build.MODELS.update(BUILDERS)
    fresh_build.MODELS.update(rescue_pumper.BUILDERS)
    for vehicle in {**BUILDERS, **rescue_pumper.BUILDERS}:
        _, built = fresh_build.build(vehicle)
        props_lib.common.export_fbx(built, f"Assets/Art/Global/Vehicles/Rescue/{vehicle}.fbx")
    props_lib.write_interactions()
