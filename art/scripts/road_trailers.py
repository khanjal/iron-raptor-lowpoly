"""Roadside trailers (docs/assets/briefs/roadside.md, group G): refrigerated, pup van, livestock, two tankers, flatbed and stock.

Faces -Y like the tractor, wheels on the road, 1 unit = 1 m. Built by road_build.py. Wheels and small solids come from road_trucks.

Coupling: the semi trailers have the kingpin 0.91 m behind the nose and the coupler plate's underside at 1.19 m, the height of the
tractor's fifth wheel (slot Kingpin).
The stock trailer has a ball socket under its gooseneck (slot GooseneckBall).

Parts common to the semi trailers (size in m, where, what carries them):
  part              size                        where                                   attaches to
  coupler plate     1.20 x 1.10 x 0.04          kingpin -0.5..+0.6, z 1.19..1.23        floor or cradle above it
  kingpin           r 0.035 x 0.10              kingpin, z 1.09..1.19                   coupler plate
  frame rails       0.10 x len x 0.28           x +-0.48, z 0.95..1.23                  floor, saddles or deck
  landing legs      sleeve 0.11 sq, shoe 0.26   x +-0.85, 2.7 behind the kingpin        sleeves into the frame, legs slide
  axles and wheels  r 0.50 duals                near the rear end                       hangers from the frame rails
  underride bar     2.40 x 0.08 x 0.10          rear end, z 0.45..0.55                  two uprights to the rear sill
  mud flaps         0.58 x 0.02 x 0.75          behind the last axle                    arms on the frame rails
"""

import math
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))

import bpy  # noqa: E402,F401  (bpy before mathutils)
from mathutils import Vector as V  # noqa: E402

import appliance_kit as kit  # noqa: E402
import fresh_lib as lib  # noqa: E402
import props_lib  # noqa: E402
import road_trucks as rt  # noqa: E402

box = rt.box

# ----- swatches -------------------------------------------------------------------------------------------------------------------
FRAME, TRIM, HARD, GALV = "metal_dark", "office_grey", "hair_grey", "metal_galv"
SIDE, ROOF, DOORS, LINING = "enamel_white", "porcelain", "egg_white", "enamel_cream"
BLUE, RED, VOIDS, LEGS = "truck_blue", "label_red", "shadow", "black_c"
RODS, SKIRT, AMBER, FLAPS = "siding_grey", "concrete", "orange_cat", "rubber_b"
TURN, INNER, LOCKS, VENT = "food_orange", "rock", "office_dark", "wood_grey"
LIDS, LADDER, COVER, HOSES = "office_grey", "fur_grey", "office_grey", "office_dark"
SILL = "grey_cat"                        # the rear sill where office_grey already names something else
PLACARD, RIM_WHITE, VALVES = "cap_red", "white_b", "flannel"
PLATE, PLANK, SEAM, CARTON = "label_white", "wood_light", "wood_dark", "tan_uniform"
UNIT, ENGINE, PUMP, COIL = "paint_white", "grey_suit", "fur_grey", "black_b"
TANKS = "grey_cat"

HINGE, SLIDE = "hinge", "slide"
DOOR, STRAP = "Door", "paint_yellow"     # a moving part's name, and the color of straps and load bars
SIDES = ((1, "R"), (-1, "L"))            # the sign of x and the letter: the right door is at +X seen from behind
KING_Z, KING_BACK = 1.19, 0.91
AXLE_R = 0.50
FLOOR = 1.30
HALF, WALL = 1.295, 0.05                 # outer half width and wall thickness of a 2.59 m body
RAIL_X = (0.43, 0.53)
LEG_X = 0.85


# ===== small helpers ==============================================================================================================
def rect(u0, v0, u1, v1):
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


def vertical(p, color, outline, z0, z1):
    """A plan outline extruded from z0 to z1."""
    kit.skin(p, [kit.ring("z", z0, outline), kit.ring("z", z1, outline)], color)


def top_face(p, color, outline, z0, z1, marks=()):
    """A closed slab from z0 to z1 whose upper face carries the marks."""
    rt.slab_face(p, color, outline, lambda u, v: (u, v, z1), (0, 0, 1), (0, 0, z0 - z1), list(marks))


def end_face(p, color, outline, y, depth, way, marks=()):
    """A closed upright plate across the trailer: its face at y looking along y by `way`, `depth` thick."""
    rt.slab_face(p, color, outline, lambda u, v: (u, y, v), (0, way, 0), (0, -way * depth, 0), list(marks))


def side_face(p, color, outline, x, depth, way, marks=()):
    """A closed upright plate along the trailer: its face at x looking along x by `way`."""
    rt.slab_face(p, color, outline, lambda u, v: (x, u, v), (way, 0, 0), (-way * depth, 0, 0), list(marks))


def nose_path(half, y_nose, y_end, radius, steps=4):
    """The plan of a body's side walls and rounded nose: from the right rear end forward, round the nose and back on the left."""
    path = [(half, y_end)]
    for side, start in ((1, 0.0), (-1, math.pi / 2)):
        cx = side * (half - radius)
        for k in range(steps + 1):
            a = -(start + math.pi / 2 * k / steps)
            path.append((cx + radius * math.cos(a), y_nose + radius + radius * math.sin(a)))
    path.append((-half, y_end))
    return path


def seamed(path, half, seams):
    """The plan path with a pair of points round each panel seam on both straight sides."""
    cuts = sorted(y + d for y in seams for d in (-0.012, 0.012))
    return path[:1] + [(half, y) for y in reversed(cuts)] + path[1:-1] + [(-half, y) for y in cuts] + path[-1:]


def wall_shell(p, y_nose, y_end, radius, levels, colors, lining=LINING, half=HALF, thick=WALL, seams=()):
    """The two side walls and the rounded nose as one solid: outer faces colored band by band, with thin panel seams at the
    stations in `seams`, inner faces lined."""
    outer = seamed(nose_path(half, y_nose, y_end, radius), half, seams)
    inner = nose_path(half - thick, y_nose + thick, y_end, radius - thick)
    plan = outer + inner[::-1]
    rings = [[(x, y, z) for x, y in plan] for z in levels]
    count, first = len(plan), len(outer)

    def pick(band, k):
        k %= count
        if first <= k < count - 1:
            return lining
        if k < first - 1 and any(abs((plan[k][1] + plan[k + 1][1]) / 2 - y) < 0.011 for y in seams):
            return TRIM
        return colors[band]

    rt.faceted(p, rings, pick)


def body_plan(y_nose, y_end, radius, half):
    """The closed plan of a floor or a roof inside the walls."""
    return nose_path(half, y_nose, y_end, radius)


def marker(p, s, x_face, y, z):
    """An amber marker lamp standing off a side wall."""
    rt.dot(p, AMBER, "x", s * (x_face + 0.02), s * 0.024, (y, z), 0.07, n=8)


# ===== running gear ===============================================================================================================
def coupler(p, yk):
    """The coupler plate with its kingpin: its underside is the fifth wheel's top."""
    outline = [(-0.60, yk - 0.40), (-0.48, yk - 0.50), (0.48, yk - 0.50), (0.60, yk - 0.40), (0.60, yk + 0.60), (-0.60, yk + 0.60)]
    vertical(p, FRAME, outline, KING_Z, KING_Z + 0.04)
    rt.turned(p, HARD, "z", [(KING_Z - 0.10, 0.034), (KING_Z - 0.075, 0.034), (KING_Z - 0.07, 0.026), (KING_Z + 0.01, 0.026)],
              (0.0, yk), n=8)
    p.slot("Kingpin", (0.0, yk, KING_Z), (0.96, 0.96, 0.10))


def rails(p, y0, y1, z0=0.95, z1=1.23, crosses=()):
    """Two frame rails and their cross members at the given stations."""
    for s in (-1, 1):
        box(p, FRAME, s * RAIL_X[0], s * RAIL_X[1], y0, y1, z0, z1)
    for y in crosses:
        box(p, FRAME, -1.22, 1.22, y - 0.04, y + 0.04, z1 - 0.07, z1 - 0.005)


def bogie(p, axles, rail_z=0.95, r=AXLE_R):
    """Dual wheels on each axle station, the axle tubes and their hangers up to the rails."""
    names = ("F", "R") if len(axles) == 2 else ("",)
    for name, y in zip(names, axles):
        rt.drive_axle(p, y, x_hub=0.6206, r=r)
        for s, side in SIDES:
            rt.dual_wheels(p, f"Wheel_{name}{side}", s, y, r=r)
            box(p, FRAME, s * RAIL_X[0], s * RAIL_X[1], y - 0.22, y + 0.22, r - 0.03, rail_z + 0.01)


def flaps(p, y):
    for s in (-1, 1):
        rt.mud_flap(p, s, y, x0=0.66, x1=1.22, rail=RAIL_X[1])


def legs(p, y, top=1.22):
    """Landing legs: square sleeves from the frame, a brace, and the two inner legs with their shoes that wind up 0.3 m."""
    for s in (-1, 1):
        x = s * LEG_X
        outer, inner = rect(x - 0.065, y - 0.065, x + 0.065, y + 0.065), rect(x - 0.042, y - 0.042, x + 0.042, y + 0.042)
        kit.skin(p, [kit.ring("z", 0.52, outer), kit.ring("z", top, outer), kit.ring("z", top, inner), kit.ring("z", 0.52, inner)],
                 LEGS, loop=True)
        box(p, FRAME, s * (RAIL_X[1] - 0.01), s * (LEG_X - 0.06), y - 0.04, y + 0.04, top - 0.14, top - 0.06)
    box(p, FRAME, -LEG_X + 0.06, LEG_X - 0.06, y - 0.025, y + 0.025, 0.74, 0.80)
    rt.pipe(p, HARD, [(LEG_X + 0.06, y, 0.90), (LEG_X + 0.20, y, 0.90), (LEG_X + 0.20, y, 0.72)], 0.016, n=4)
    with p.part("Legs", pivot=(0.0, y, 0.5), kind=SLIDE, axis="z", limit=0.30):
        for s in (-1, 1):
            x = s * LEG_X
            box(p, INNER, x - 0.0422, x + 0.0422, y - 0.0422, y + 0.0422, 0.04, 0.86)
            vertical(p, FRAME, rect(x - 0.13, y - 0.13, x + 0.13, y + 0.13), 0.0, 0.05)


def underride(p, y_end, top=1.14):
    """The rear bumper bar under the doors on two uprights."""
    box(p, FRAME, -1.20, 1.20, y_end - 0.12, y_end - 0.04, 0.45, 0.55)
    for s in (-1, 1):
        box(p, FRAME, s * RAIL_X[0], s * RAIL_X[1], y_end - 0.11, y_end - 0.05, 0.54, top)


def rear_sill(p, y_end, z0=1.10, z1=FLOOR - 0.002, color=TRIM):
    """The sill beam across the rear with the tail lamps and the license plate."""
    box(p, color, -HALF + 0.006, HALF - 0.006, y_end - 0.12, y_end + 0.002, z0, z1)
    tail_lamps(p, y_end, (z0 + z1) / 2)


def tail_lamps(p, y_end, z, outer=1.13):
    """Three lamps a side and the license plate between them, on the rear face at y_end."""
    for s in (-1, 1):
        for k, shade in enumerate((RED, RED, TURN)):
            rt.dot(p, shade, "y", y_end + 0.012, 0.02, (s * (outer - 0.17 * k), z), 0.06)
    end_face(p, PLATE, rect(-0.17, z - 0.07, 0.17, z + 0.07), y_end + 0.012, 0.014, 1,
             [(FRAME, rect(-0.12, z - 0.02, 0.12, z + 0.02))])


# ===== rear swing doors ===========================================================================================================
def swing_door(p, role, s, y_end, z0, z1, color, rods=True, hw=HALF, swing=255.0, vent=False):
    """A door on side s that swings out and round by `swing` degrees, on pins carried by arms from the corner post."""
    px, py = s * (hw + 0.02), y_end + 0.06
    heights = [z0 + 0.18, (z0 + z1) / 2, z1 - 0.18]
    for z in heights:
        rt.pipe(p, FRAME, [(s * (hw - 0.006), y_end - 0.012, z), (px, py, z)], 0.007, n=4)
        rt.pin(p, (px, py, z), "z", z - 0.07, z + 0.07, half=0.006)
    with p.part(role, pivot=(px, py, z0), kind=HINGE, axis="z", limit=s * -swing):
        u0, u1 = sorted((s * 0.002, px - s * 0.035))
        slots = [(VOIDS, rect(0.40, 2.52 + 0.09 * k, 0.70, 2.56 + 0.09 * k)) for k in range(4)] if vent else []
        end_face(p, color, rect(u0, z0, u1, z1), y_end + 0.044, 0.04, 1, slots)
        for z in heights:
            rt.turned(p, HARD, "z", [(z - 0.055, 0.0195), (z + 0.055, 0.0195)], (px, py), n=8)
            box(p, HARD, px - s * 0.09, px - s * 0.012, y_end + 0.040, y_end + 0.062, z + 0.015, z + 0.05)
        if rods:
            _lock_rods(p, s, hw, y_end, z0, z1)
        if vent:
            for x in (0.374, 0.726):
                box(p, FRAME, x - 0.014, x + 0.014, y_end + 0.040, y_end + 0.062, 2.47, 3.24)
    if vent:
        _vent_slide(p, role, y_end + 0.044)


def _vent_slide(p, door, y):
    """The little sliding door over the vent in a rear door, lifting between two runners."""
    with p.part("VentDoor", pivot=(0.55, y, 2.50), kind=SLIDE, axis="z", limit=0.36, on=door):
        box(p, VENT, 0.3878, 0.7122, y + 0.0004, y + 0.012, 2.50, 2.85)
        box(p, FRAME, 0.51, 0.59, y + 0.011, y + 0.022, 2.54, 2.58)


def _lock_rods(p, s, hw, y_end, z0, z1):
    """Two upright lock bars with their cams and a handle on a door's outer face."""
    for x in (s * hw * 0.22, s * hw * 0.62):
        box(p, LOCKS, x - 0.016, x + 0.016, y_end + 0.042, y_end + 0.058, z0 + 0.03, z1 - 0.03)
        for z in (z0 + 0.06, z1 - 0.06):
            box(p, FRAME, x - 0.04, x + 0.04, y_end + 0.042, y_end + 0.060, z - 0.025, z + 0.025)
        box(p, LOCKS, x - s * 0.02, x + s * 0.26, y_end + 0.050, y_end + 0.066, z0 + 0.55, z0 + 0.59)


# ===== refrigerated van ===========================================================================================================
def _van_floor(p, y_nose, y_end, color, strip, strips):
    """The floor inside the walls with its ribs or planks as color strips in the face."""
    plan = body_plan(y_nose + 0.04, y_end - 0.005, 0.27, HALF - 0.035)
    step = 2.0 / strips
    marks = [(strip, rect(-1.0 + step * k, y_nose + 0.45, -1.0 + step * k + step * 0.28, y_end - 0.10)) for k in range(strips)]
    top_face(p, color, plan, KING_Z + 0.03, FLOOR, marks)


def _roof(p, y_nose, y_end, z, color=ROOF):
    top_face(p, color, body_plan(y_nose + 0.012, y_end - 0.003, 0.29, HALF - 0.012), z - 0.01, z + 0.05)


def _cargo(p, y):
    """Two pallets of cartons on the floor near the nose, a part of their own that lifts out."""
    with p.part("Load", pivot=(0.0, y, FLOOR), kind=SLIDE, axis="z", limit=0.30):
        for x, yy, high in ((-0.60, y, 3), (0.60, y + 0.2, 2)):
            for k in (-0.40, 0.0, 0.40):
                box(p, PLANK, x + k - 0.06, x + k + 0.06, yy - 0.5, yy + 0.5, FLOOR - 0.0003, FLOOR + 0.09)
            box(p, PLANK, x - 0.5, x + 0.5, yy - 0.5, yy + 0.5, FLOOR + 0.088, FLOOR + 0.12)
            for level in range(high):
                z = FLOOR + 0.118 + level * 0.50
                kit.block(p, CARTON, (x - 0.46 + 0.03 * level, yy - 0.45, z), (x + 0.46 - 0.03 * level, yy + 0.45, z + 0.50),
                          r=0.02)


def _unit_tank(p, y0, y1):
    """The cooling unit's fuel tank, strapped under the floor on the right."""
    x, z, r = 0.90, 0.80, 0.29
    rt.turned(p, TANKS, "y", [(y0, r - 0.05), (y0 + 0.05, r), (y1 - 0.05, r), (y1, r - 0.05)], (x, z), n=12)
    for y in (y0 + 0.25, y1 - 0.25):
        rt.turned(p, FRAME, "y", [(y - 0.03, r + 0.008), (y + 0.03, r + 0.008)], (x, z), n=12)
        box(p, FRAME, x - 0.04, x + 0.04, y - 0.025, y + 0.025, z + r - 0.01, 1.23)
    rt.turned(p, FRAME, "x", [(x + r - 0.02, 0.05), (x + r + 0.04, 0.05)], (y0 + 0.5, z + 0.08), n=8)


def _cooling_unit(p, y_nose):
    """The refrigeration unit on the nose: a hollow case with a diesel, compressor and radiator behind a hinged service door."""
    yf, yb = y_nose - 0.40, y_nose + 0.02
    outline = kit.rrect(-0.95, 0.95, 2.45, 3.98, 0.08, 0.22, seg=2)
    hole = kit.rrect(-0.68, 0.68, 2.62, 3.55, 0.03, seg=2)
    kit.shell(p, UNIT, VOIDS, outline, hole, yf, yb, y_nose - 0.04)
    end_face(p, UNIT, rect(-0.50, 3.66, 0.50, 3.84), yf - 0.001, 0.02, -1,
             [(VOIDS, rect(-0.45 + 0.19 * k, 3.69, -0.33 + 0.19 * k, 3.81)) for k in range(5)])
    y = y_nose - 0.17
    box(p, ENGINE, -0.58, -0.05, y - 0.17, yb - 0.04, 2.615, 3.00)
    box(p, PUMP, -0.52, -0.12, y - 0.12, y + 0.10, 2.99, 3.10)
    for k in range(4):
        rt.dot(p, HARD, "y", y - 0.19, -0.03, (-0.49 + 0.13 * k, 2.86), 0.035)
    rt.turned(p, PUMP, "y", [(y - 0.16, 0.17), (yb - 0.03, 0.17)], (0.32, 2.80), n=10)
    rt.turned(p, FRAME, "y", [(y - 0.20, 0.11), (y - 0.155, 0.11)], (0.32, 2.80), n=8)
    rt.turned(p, FRAME, "y", [(y - 0.20, 0.09), (y - 0.16, 0.09)], (-0.30, 2.78), n=8)
    rt.pipe(p, COIL, [(-0.30, y - 0.19, 2.87), (0.32, y - 0.19, 2.91)], 0.014, n=4)
    rt.pipe(p, "copper", [(0.32, y - 0.08, 2.93), (0.45, y - 0.08, 3.25), (0.10, y - 0.08, 3.40), (-0.55, y - 0.08, 3.30),
                          (-0.40, y - 0.08, 3.05)], 0.022, n=5)
    box(p, FRAME, 0.02, 0.62, y - 0.02, yb - 0.03, 3.20, 3.52)
    _service_door(p, yf)


def _service_door(p, yf):
    px, py = -0.71, yf - 0.02
    for z in (2.78, 3.42):
        rt.pin(p, (px, py, z), "z", z - 0.07, z + 0.07)
        box(p, FRAME, px - 0.006, px + 0.006, py, yf + 0.004, z - 0.085, z - 0.069)
    with p.part("ServiceDoor", pivot=(px, py, 3.08), kind=HINGE, axis="z", limit=-110.0):
        for z in (2.78, 3.42):
            rt.turned(p, HARD, "z", [(z - 0.055, 0.0197), (z + 0.055, 0.0197)], (px, py), n=8)
        slots = [(VOIDS, rect(-0.45, 2.76 + 0.12 * k, 0.45, 2.82 + 0.12 * k)) for k in range(4)]
        end_face(p, RODS, rect(px, 2.60, 0.71, 3.58), py - 0.019, 0.037, -1, slots)
        box(p, FRAME, 0.56, 0.62, py - 0.045, py - 0.018, 3.20, 3.36)


def reefer(name="RS_Trailer_Reefer_01"):
    """A 14.6 m refrigerated trailer with its cooling unit on the nose.

    Color sections (swatch: section name): enamel_white: Side walls; truck_blue: Stripe; porcelain: Roof; egg_white: Rear doors;
    enamel_cream: Lining; metal_galv: Floor; rock: Inner legs; paint_white: Cooling unit; siding_grey: Service door; office_dark:
    Lock rods; wood_grey: Vent door; office_grey: Frame trim; metal_dark: Frame; black_c: Leg sleeves; concrete: Skirts and kick
    band; grey_cat: Cooling fuel tank; beard_grey: Rims and hubs; rubber: Tires; hair_grey: Hinges and kingpin; rubber_b: Mud
    flaps; orange_cat: Marker lamps; label_red: Tail lamps; food_orange: Turn lamps; label_white: License plate; grey_suit: Engine
    block; fur_grey: Compressor; copper: Coolant pipe; black_b: Drive belt; shadow: Openings; wood_light: Pallets; tan_uniform:
    Cartons.
    """
    p = props_lib.Prop(name)
    y_nose, y_end = -7.30, 7.30
    yk = y_nose + KING_BACK
    wall_shell(p, y_nose, y_end, 0.30, [1.20, 1.48, 1.62, 1.80, 3.90, 4.02], [SKIRT, SIDE, BLUE, SIDE, TRIM],
               seams=[y_nose + 2.0 + 2.1 * k for k in range(6)])
    _van_floor(p, y_nose, y_end, GALV, TRIM, 7)
    _roof(p, y_nose, y_end, 4.01)
    for y in (y_nose + 2.5, y_nose + 6.0, y_nose + 9.5):
        for s in (-1, 1):
            marker(p, s, HALF, y, 3.96)
    for s in (-1, 1):
        marker(p, s, HALF, y_nose + 0.6, 3.96)
        marker(p, s, HALF, y_end - 0.10, 1.20)
        side_face(p, SKIRT, [(yk + 4.9, 0.50), (y_end - 4.5, 0.50), (y_end - 4.2, 1.21), (yk + 4.6, 1.21)], s * 1.27, 0.025, s)
    box(p, TRIM, -1.25, 1.25, y_end - 0.09, y_end - 0.004, 3.90, 4.0)
    rear_sill(p, y_end)
    for s in (-1, 1):
        swing_door(p, "DoorRight" if s > 0 else "DoorLeft", s, y_end, FLOOR, 3.93, DOORS, vent=s > 0)
    coupler(p, yk)
    rails(p, yk + 1.5, y_end - 0.10, crosses=(yk + 2.7, y_end - 4.0, y_end - 2.1, y_end - 0.5))
    legs(p, yk + 2.7)
    bogie(p, (y_end - 2.75, y_end - 1.45))
    flaps(p, y_end - 0.70)
    underride(p, y_end)
    _cargo(p, y_nose + 1.0)
    _unit_tank(p, yk + 3.15, yk + 4.45)
    _cooling_unit(p, y_nose)
    return p


# ===== pup van ====================================================================================================================
def _ribs(p, y0, y1, count, z0, z1):
    """Upright posts proud of both side walls."""
    step = (y1 - y0) / count
    for k in range(count + 1):
        y = y0 + step * k
        for s in (-1, 1):
            box(p, TRIM, s * (HALF - 0.004), s * (HALF + 0.014), y - 0.03, y + 0.03, z0, z1)


def _roll_door(p, y_end, z_top):
    """The one-piece door that swings up to lie under the roof."""
    pivot = (0.0, y_end - 0.045, z_top)
    for s in (-1, 1):
        rt.pin(p, (0.0, pivot[1], z_top), "x", s * 1.20, s * 1.248)
    with p.part(DOOR, pivot=pivot, kind=HINGE, axis="x", limit=-90.0):
        rt.turned(p, HARD, "x", [(-1.21, 0.02), (1.21, 0.02)], (pivot[1], z_top), n=8)
        grooves = [(TRIM, rect(-1.18, FLOOR + 0.42 * k, 1.18, FLOOR + 0.42 * k + 0.035)) for k in range(1, 6)]
        end_face(p, DOORS, rect(-1.24, FLOOR + 0.004, 1.24, z_top), y_end - 0.028, 0.032, 1, grooves)
        box(p, FRAME, -0.12, 0.12, y_end - 0.032, y_end - 0.006, FLOOR + 0.12, FLOOR + 0.18)


def dry_van(name="RS_Trailer_Dry_01"):
    """An 8.5 m pup van with a door that lifts under the roof.

    Color sections (swatch: section name): paint_white: Side walls; cloth_red: Stripe; porcelain: Roof; egg_white: Rear door;
    enamel_cream: Lining; office_grey: Posts and trim; wood_light: Floor planks; wood_dark: Plank seams; paint_yellow: Load bars;
    metal_dark: Frame; black_c: Leg sleeves; rock: Inner legs; beard_grey: Rims and hubs; rubber: Tires; hair_grey: Hinges and
    kingpin; rubber_b: Mud flaps; orange_cat: Marker lamps; label_red: Tail lamps; food_orange: Turn lamps; label_white: License
    plate; shadow: Openings.
    """
    p = props_lib.Prop(name)
    y_nose, y_end = -4.25, 4.25
    yk = y_nose + KING_BACK
    wall_shell(p, y_nose, y_end, 0.30, [1.20, FLOOR + 0.05, 1.68, 1.90, 3.92, 4.04],
               [TRIM, "paint_white", "cloth_red", "paint_white", TRIM])
    _ribs(p, y_nose + 0.55, y_end - 0.06, 7, 1.24, 3.99)
    _van_floor(p, y_nose, y_end, PLANK, SEAM, 9)
    _roof(p, y_nose, y_end, 4.03)
    for y in (y_nose + 0.9, y_end - 2.0):
        for z in (2.05, 2.75):
            box(p, STRAP, -1.248, 1.248, y - 0.03, y + 0.03, z - 0.03, z + 0.03)
    for s in (-1, 1):
        marker(p, s, HALF, y_nose + 0.45, 3.98)
        marker(p, s, HALF, y_end - 0.3, 3.98)
    box(p, TRIM, -1.25, 1.25, y_end - 0.09, y_end - 0.004, 3.90, 4.02)
    rear_sill(p, y_end)
    _roll_door(p, y_end, 3.86)
    coupler(p, yk)
    rails(p, yk + 1.5, y_end - 0.10, crosses=(yk + 2.6, y_end - 2.4, y_end - 0.5))
    legs(p, yk + 2.6)
    bogie(p, (y_end - 1.45,))
    flaps(p, y_end - 0.70)
    underride(p, y_end)
    return p


# ===== livestock ==================================================================================================================
def _belly(y_front, y_end):
    """The stations where the floor steps down and up again: the end of the neck deck and the start of the rear deck."""
    return y_front + 4.4, y_end - 3.9


def _cattle_floors(p, y_nose, y_end):
    """Three floor levels with their risers: over the tractor, the drop belly and over the trailer's wheels."""
    a, b = _belly(y_nose, y_end)
    wood = "wood_grey"
    neck = body_plan(y_nose + 0.04, a, 0.27, HALF - 0.04)
    top_face(p, wood, neck, KING_Z + 0.03, 1.50)
    top_face(p, wood, rect(-1.252, a - 0.01, 1.252, b + 0.01), 0.62, 0.72)
    top_face(p, wood, rect(-1.252, b, 1.252, y_end - 0.004), KING_Z + 0.03, 1.40)
    for y, high in ((a, 1.50), (b, 1.40)):
        box(p, FRAME, -1.252, 1.252, y - 0.025, y + 0.025, 0.70, high - 0.10)


def _cattle_sheet(p, s, y_nose, y_end):
    """The solid lower side sheet, following the drop belly."""
    a, b = _belly(y_nose, y_end)
    outline = [(y_nose + 0.325, 1.20), (a - 0.05, 1.20), (a - 0.05, 0.56), (b + 0.05, 0.56), (b + 0.05, 1.12), (y_end - 0.006, 1.12),
               (y_end - 0.006, 1.75), (y_nose + 0.325, 1.75)]
    side_face(p, GALV, outline, s * (HALF - 0.004), 0.04, s)


def _cattle_side(p, s, y_nose, y_end, rows):
    """Side sheets between posts: the narrow slots between them are real openings."""
    _cattle_sheet(p, s, y_nose, y_end)
    a, b = _belly(y_nose, y_end)
    y0 = y_nose + 0.31
    for color, z0, z1 in rows:
        side_face(p, color, rect(y0, z0, y_end - 0.01, z1), s * (HALF - 0.008), 0.02, s)
    posts = [y0, y0 + 1.1, y0 + 2.45, y0 + 3.8, a + 0.9, a + 2.2, a + 3.5, b - 0.55, b + 0.8, b + 2.2]
    for y in posts:
        low = 0.60 if a < y < b else 1.22
        box(p, RODS, s * (HALF - 0.034), s * (HALF - 0.002), y - 0.045, y + 0.045, low, 3.924)
    for y in (y_nose + 1.5, y_nose + 7.0, y_end - 2.0):
        marker(p, s, HALF - 0.008, y, 3.895)


def _cattle_nose(p, y_nose):
    """The rounded solid front with its short side returns and two rows of vent slots."""
    end = y_nose + 0.34
    wall_shell(p, y_nose, end, 0.32, [1.20, 1.75, 2.30, 2.95, 3.40, 3.93],
               [GALV, GALV, BLUE, GALV, GALV], lining=TRIM)
    end_face(p, GALV, rect(-0.80, 2.98, 0.80, 3.36), y_nose - 0.006, 0.015, -1,
             [(VOIDS, rect(-0.72 + 0.30 * k, 3.02 + 0.18 * row, -0.50 + 0.30 * k, 3.10 + 0.18 * row))
              for k in range(5) for row in (0, 1)])


def _cattle_decks(p, y_nose, y_end):
    """The upper deck over the belly and the neck, and the hinged ramp that drops from its rear edge to the rear floor."""
    a, b = _belly(y_nose, y_end)
    hinge_y = b + 0.20
    top_face(p, "wood_light", rect(-1.262, a - 0.1, 1.262, hinge_y - 0.05), 2.54, 2.62)
    for s in (-1, 1):
        box(p, FRAME, s * 1.22, s * 1.262, a - 0.1, hinge_y - 0.05, 2.50, 2.545)
    z = 2.60
    for s in (-1, 1):
        box(p, FRAME, s * 1.22, s * 1.262, hinge_y - 0.07, hinge_y + 0.012, 2.52, z + 0.012)
    rt.pin(p, (0.0, hinge_y, z), "x", -1.255, 1.255)
    with p.part("Ramp", pivot=(0.0, hinge_y, z), kind=HINGE, axis="x", limit=-32.0):
        rt.turned(p, HARD, "x", [(-1.15, 0.02), (1.15, 0.02)], (hinge_y, z), n=8)
        cleats = [(SEAM, rect(-1.10, hinge_y + 0.28 * k, 1.10, hinge_y + 0.28 * k + 0.05)) for k in range(1, 8)]
        top_face(p, "teddy", rect(-1.15, hinge_y + 0.012, 1.15, hinge_y + 2.20), z - 0.02, z + 0.018, cleats)


def _inner_gate(p, y):
    """A barred gate across the belly, hung on the left wall, swinging towards the rear."""
    px = -1.215
    z0, z1 = 0.76, 2.42
    for z in (z0 + 0.2, z1 - 0.2):
        rt.pin(p, (px, y, z), "z", z - 0.08, z + 0.08)
        box(p, FRAME, -HALF + 0.02, px, y - 0.012, y + 0.012, z - 0.092, z - 0.075)
    with p.part("Gate", pivot=(px, y, z0), kind=HINGE, axis="z", limit=87.0):
        for z in (z0 + 0.2, z1 - 0.2):
            rt.turned(p, HARD, "z", [(z - 0.06, 0.02), (z + 0.06, 0.02)], (px, y), n=8)
        for x in (px + 0.03, 0.0, 1.20):
            box(p, TRIM, x - 0.025, x + 0.025, y - 0.012, y + 0.012, z0, z1)
        for k in range(5):
            z = z0 + 0.10 + 0.37 * k
            box(p, TRIM, px + 0.01, 1.20, y - 0.010, y + 0.010, z - 0.035, z + 0.035)


def _cattle_door(p, y_end):
    """The rear roll-up door that slides up outside the upper rear wall."""
    z0, z1 = 1.40, 2.55
    for s in (-1, 1):
        box(p, TRIM, s * 1.20, s * HALF, y_end - 0.06, y_end, 1.12, 3.915)
    box(p, TRIM, -1.22, 1.22, y_end - 0.06, y_end - 0.004, z1, z1 + 0.10)
    for k in range(4):
        z = z1 + 0.30 + 0.30 * k
        box(p, GALV, -1.21, 1.21, y_end - 0.045, y_end - 0.008, z, z + 0.14)
    for s in (-1, 1):
        box(p, FRAME, s * 1.245, s * 1.29, y_end - 0.002, y_end + 0.055, 1.40, 3.80)
    with p.part(DOOR, pivot=(0.0, y_end + 0.02, z0), kind=SLIDE, axis="z", limit=1.10):
        grooves = [(TRIM, rect(-1.18, z0 + 0.22 * k, 1.18, z0 + 0.22 * k + 0.03)) for k in range(1, 5)]
        end_face(p, DOORS, rect(-1.2448, z0, 1.2448, z1), y_end + 0.028, 0.028, 1, grooves)
        box(p, FRAME, -0.15, 0.15, y_end + 0.026, y_end + 0.052, z0 + 0.07, z0 + 0.12)


def cattle(name="RS_Trailer_Cattle_01"):
    """A 14.6 m livestock trailer with a drop belly, two decks, an inner gate and a deck ramp.

    Color sections (swatch: section name): metal_galv: Side sheets and bars; truck_blue: Stripe; siding_grey: Posts; porcelain: Roof;
    egg_white: Rear door; office_grey: Gate and trim; wood_grey: Floors; wood_light: Upper deck; teddy: Ramp; wood_dark: Ramp
    cleats; metal_dark: Frame; black_c: Leg sleeves; rock: Inner legs; beard_grey: Rims and hubs; rubber: Tires; hair_grey:
    Hinges and kingpin; rubber_b: Mud flaps; orange_cat: Marker lamps; label_red: Tail lamps; food_orange: Turn lamps;
    label_white: License plate; shadow: Openings.
    """
    p = props_lib.Prop(name)
    y_nose, y_end = -7.30, 7.30
    yk = y_nose + KING_BACK
    rows = [(GALV, 1.84, 2.09), (BLUE, 2.18, 2.80), (GALV, 2.89, 3.14), (GALV, 3.23, 3.48), (GALV, 3.57, 3.918)]
    for s in (-1, 1):
        _cattle_side(p, s, y_nose, y_end, rows)
    _cattle_nose(p, y_nose)
    _cattle_floors(p, y_nose, y_end)
    _roof(p, y_nose, y_end, 3.925)
    _cattle_decks(p, y_nose, y_end)
    _inner_gate(p, _belly(y_nose, y_end)[0] + 1.6)
    _cattle_door(p, y_end)
    box(p, TRIM, -1.22, 1.22, y_end - 0.06, y_end - 0.004, 3.80, 3.915)
    rear_sill(p, y_end, z0=1.08, z1=1.38)
    coupler(p, yk)
    a, b = _belly(y_nose, y_end)
    rails(p, yk + 1.5, a, crosses=(yk + 2.7,))
    rails(p, b, y_end - 0.10, z1=1.24, crosses=(y_end - 2.1, y_end - 0.5))
    legs(p, yk + 2.7)
    bogie(p, (y_end - 2.75, y_end - 1.45))
    flaps(p, y_end - 0.70)
    underride(p, y_end, top=1.12)
    return p


# ===== tankers ====================================================================================================================
def tank(p, color, y0, y1, cz, rx, rz, belly=0.0, stripe=None, n=20, p_exp=2.0):
    """A closed tank with dished ends from y0 to y1, its middle sagging by `belly`, with a stripe band on each side."""
    span = y1 - y0
    stations = [(0.0, 0.72), (0.012, 0.94), (0.05, 1.0), (0.30, 1.0), (0.45, 1.0), (0.55, 1.0), (0.70, 1.0), (0.95, 1.0),
                (0.988, 0.94), (1.0, 0.72)]
    rings = []
    for t, scale in stations:
        sag = belly * max(0.0, 1.0 - abs(t - 0.5) / 0.35)
        height = rz * scale + sag / 2
        rings.append(kit.ring("y", y0 + span * t, kit.oval(0.0, cz - sag / 2, rx * scale, height, n=n, p=p_exp)))
    bands = {n - 2, n // 2 + 1}
    rt.faceted(p, rings, lambda i, k: stripe if stripe and k in bands else color)


def tank_top(cz, rz, x, rx, p_exp=2.0):
    """The height of an oval tank's upper surface x from its middle."""
    return cz + rz * (1.0 - (abs(x) / rx) ** p_exp) ** (1.0 / p_exp)


def manhole(p, number, y, z_top, radius=0.24):
    """A raised collar with a dark throat and a lid that tips back on a pin between two ears."""
    zc = z_top + 0.11
    outer, inner = kit.oval(0.0, y, radius, radius, n=10), kit.oval(0.0, y, radius - 0.06, radius - 0.06, n=10)
    kit.skin(p, [kit.ring("z", z_top - 0.08, outer), kit.ring("z", zc, outer), kit.ring("z", zc, inner),
                 kit.ring("z", z_top - 0.08, inner)], GALV, loop=True)
    vertical(p, VOIDS, inner, z_top - 0.03, z_top + 0.008)
    pz, py = zc + 0.022, y + radius + 0.03
    for s in (-1, 1):
        box(p, FRAME, s * 0.092, s * 0.112, y + radius - 0.06, py + 0.02, zc - 0.05, zc - 0.008)
        box(p, FRAME, s * 0.0925, s * 0.1115, py - 0.012, py + 0.019, zc - 0.01, pz + 0.012)
    rt.pin(p, (0.0, py, pz), "x", -0.095, 0.095)
    with p.part(f"Lid_{number}", pivot=(0.0, py, pz), kind=HINGE, axis="x", limit=-105.0):
        rt.turned(p, HARD, "x", [(-0.090, 0.019), (0.090, 0.019)], (py, pz), n=8)
        box(p, HARD, -0.05, 0.05, y + radius - 0.05, py - 0.008, zc + 0.012, zc + 0.038)
        kit.skin(p, [kit.ring("z", zc - 0.0004, outer), kit.ring("z", zc + 0.035, outer),
                     kit.ring("z", zc + 0.055, kit.inset(outer, 0.05))], LIDS)
        box(p, FRAME, -0.04, 0.04, y - radius + 0.02, y - radius + 0.07, zc + 0.04, zc + 0.08)


def ladder(p, x, y, z0, z1, standoff_y):
    """Two rails and rungs standing off a tank's rear end."""
    for s in (-1, 1):
        box(p, LADDER, x + s * 0.17, x + s * 0.21, y - 0.02, y + 0.02, z0, z1)
        for z in (z0 + 0.55, z1 - 0.55):
            box(p, LADDER, x + s * 0.175, x + s * 0.205, standoff_y, y, z - 0.02, z + 0.02)
    count = int((z1 - z0) / 0.32)
    for k in range(1, count + 1):
        z = z0 + 0.32 * k - 0.1
        box(p, LADDER, x - 0.175, x + 0.175, y - 0.012, y + 0.012, z - 0.012, z + 0.012)


def _side_ladder(p, y, r, cz):
    """A ladder up the right side of the round tank, from the frame's underside: rails and rungs on brackets to the frame and to
    the shell at its middle and top."""
    x, z0, z1 = 1.12, 0.95, cz + r - 0.25
    for s in (-1, 1):
        box(p, LADDER, x - 0.02, x + 0.02, y + s * 0.17, y + s * 0.21, z0, z1)
        for z in (1.12, cz - 0.25, z1 - 0.11):
            x_in = RAIL_X[1] - 0.01 if z < cz - r else math.sqrt(r * r - (z - cz) ** 2) - 0.05
            box(p, LADDER, x_in, x - 0.015, y + s * 0.168, y + s * 0.212, z - 0.035, z + 0.035)
    for k in range(1, int((z1 - z0) / 0.32) + 1):
        z = z0 + 0.32 * k - 0.1
        box(p, LADDER, x - 0.012, x + 0.012, y - 0.175, y + 0.175, z - 0.012, z + 0.012)


def saddle(p, y, z_top, half=0.75):
    """A cradle between the frame and the tank."""
    end_face(p, FRAME, [(-0.50, 0.96), (0.50, 0.96), (half, z_top), (-half, z_top)], y + 0.06, 0.12, 1)


def _placard(p, x_face, s, y, z):
    """A hazard diamond: a red square on point with a white border, no words."""
    plate = [(y, z - 0.26), (y + 0.26, z), (y, z + 0.26), (y - 0.26, z)]
    inner = [(y, z - 0.21), (y + 0.21, z), (y, z + 0.21), (y - 0.21, z)]
    flame = [(y - 0.07, z - 0.05), (y + 0.07, z - 0.05), (y + 0.02, z + 0.11)]
    side_face(p, RIM_WHITE, plate, s * x_face, 0.05, s, [(PLACARD, inner), (RIM_WHITE, flame)])


def _valve_bay(p, y):
    """A compartment under the right side with valves behind a cover hinged at its top."""
    x0, x1 = 0.55, 1.20
    z0, z1 = 0.62, 1.24
    box(p, FRAME, x0, x0 + 0.03, y - 0.6, y + 0.6, z0, z1)
    for z in (z0 + 0.003, z1 - 0.033):
        box(p, FRAME, x0 + 0.005, x1 - 0.002, y - 0.595, y + 0.595, z, z + 0.03)
    for side in (-1, 1):
        box(p, FRAME, x0 + 0.01, x1, y + side * 0.57, y + side * 0.598, z0 + 0.008, z1 - 0.008)
    for k in (-0.3, 0.0, 0.3):
        rt.pipe(p, HARD, [(x0 + 0.02, y + k, 0.90), (1.02, y + k, 0.90), (1.08, y + k, 0.74)], 0.055, n=6)
        rt.turned(p, VALVES, "x", [(0.82, 0.085), (0.85, 0.085)], (y + k, 0.90), n=8)
    px, pz = x1 + 0.02, z1 + 0.004
    for k in (-0.45, 0.45):
        rt.pin(p, (px, y + k, pz), "y", y + k - 0.07, y + k + 0.07)
        box(p, FRAME, x1 - 0.02, px - 0.004, y + k - 0.085, y + k - 0.068, pz - 0.012, pz + 0.006)
    with p.part("ValveDoor", pivot=(px, y, pz), kind=HINGE, axis="y", limit=-105.0):
        for k in (-0.45, 0.45):
            rt.turned(p, HARD, "y", [(y + k - 0.055, 0.0197), (y + k + 0.055, 0.0197)], (px, pz), n=8)
        side_face(p, COVER, rect(y - 0.565, z0 + 0.01, y + 0.565, pz - 0.019), px + 0.019, 0.037, 1,
                  [(VOIDS, rect(y - 0.10, z0 + 0.08, y + 0.10, z0 + 0.13))])


def _hose_tubes(p, y0, y1, x, z, supports):
    """A long hose carrier on each side with dark open ends, hung on straps."""
    for s in (-1, 1):
        rt.turned(p, HOSES, "y", [(y0, 0.13), (y1, 0.13)], (s * x, z), n=8)
        for y in (y0 - 0.006, y1 + 0.006):
            rt.turned(p, VOIDS, "y", [(y - 0.008, 0.095), (y + 0.008, 0.095)], (s * x, z), n=8)
        for y in supports:
            box(p, FRAME, s * (RAIL_X[0] + 0.01), s * (x + 0.02), y - 0.03, y + 0.03, z + 0.10, z + 0.16)


def _tank_gear(p, y_nose, y_end, axles, saddles, top):
    """The running gear shared by the tankers: coupler, frame, saddles, legs, wheels, flaps, bar and lamps."""
    yk = y_nose + KING_BACK
    coupler(p, yk)
    box(p, FRAME, -0.55, 0.55, yk - 0.35, yk + 1.55, 1.22, top)
    rails(p, yk + 1.4, y_end - 0.40, crosses=(yk + 2.6,))
    for y in saddles:
        saddle(p, y, top + 0.04)
    legs(p, yk + 2.7)
    bogie(p, axles)
    flaps(p, axles[-1] + 0.72)
    underride(p, y_end - 0.30, top=1.14)
    rear_sill(p, y_end - 0.30, z0=0.96, z1=1.20, color=SILL)
    for s in (-1, 1):
        marker(p, s, RAIL_X[1], yk + 2.0, 1.10)
        marker(p, s, RAIL_X[1], y_end - 3.9, 1.10)


def fuel_tanker(name="RS_Trailer_Tanker_01"):
    """A 13 m polished oval fuel tank with four manholes, a catwalk and a valve bay.

    Color sections (swatch: section name): metal_galv: Tank shell; cloth_red: Stripe; office_grey: Lids and valve cover;
    flannel: Valve wheels; grey_cat: Rear sill; office_dark: Hose tubes; fur_grey: Ladder; metal_dark: Frame; black_c: Leg
    sleeves; rock: Inner legs; beard_grey: Rims and hubs; rubber: Tires; hair_grey: Pipes and hinges; concrete: Catwalk;
    rubber_b: Mud flaps; orange_cat: Marker lamps; label_red: Tail lamps; food_orange: Turn lamps; label_white: License plate;
    cap_red: Placards; white_b: Placard borders; shadow: Openings.
    """
    p = props_lib.Prop(name)
    y_nose, y_end = -6.50, 6.50
    cz, rx, rz = 2.28, 1.24, 0.86
    tank(p, GALV, y_nose, y_end - 0.30, cz, rx, rz, belly=0.14, stripe="cloth_red", p_exp=2.3)
    top = tank_top(cz, rz, 0.0, rx, 2.3)
    for i, y in enumerate((-4.4, -1.8, 0.8, 3.4)):
        manhole(p, i + 1, y, top)
    z_walk = tank_top(cz, rz, 0.55, rx, 2.3)
    for s in (-1, 1):
        top_face(p, SKIRT, rect(0.34, -5.3, 0.62, 5.5) if s > 0 else rect(-0.62, -5.3, -0.34, 5.5),
                 z_walk - 0.05, z_walk + 0.075,
                 [(VOIDS, rect(s * 0.48 - 0.09, -5.0 + 0.52 * k, s * 0.48 + 0.09, -4.8 + 0.52 * k)) for k in range(0, 20, 2)])
    for s in (-1, 1):
        _placard(p, rx + 0.012, s, 2.2, cz - 0.02)
    ladder(p, -0.55, y_end - 0.18, 0.62, top + 0.20, y_end - 0.34)
    _valve_bay(p, -0.8)
    _hose_tubes(p, 0.2, 2.9, 0.98, 1.12, (0.6, 2.5))
    _tank_gear(p, y_nose, y_end, (y_end - 3.05, y_end - 1.75), (-3.6, -0.8, 1.9, y_end - 2.4), 1.55)
    box(p, FRAME, RAIL_X[0], 0.60, -1.40, -0.20, 1.20, 1.55)
    return p


def _pump_cabinet(p, y_end):
    """The open-backed cabinet with the milk pump and its hose, closed by two doors."""
    y0, y1 = y_end - 0.34, y_end + 0.12
    x, z0, z1 = 0.85, 1.20, 2.45
    box(p, GALV, -x, x, y0, y0 + 0.04, z0, z1)
    for z in (z0, z1 - 0.04):
        box(p, GALV, -x, x, y0 + 0.02, y1, z, z + 0.04)
    for s in (-1, 1):
        box(p, GALV, s * (x - 0.04), s * x, y0 + 0.02, y1, z0 + 0.02, z1 - 0.02)
    y = y0 + 0.22
    rt.turned(p, ENGINE, "x", [(-0.62, 0.17), (-0.22, 0.17)], (y, 1.46), n=10)
    rt.turned(p, ENGINE, "x", [(-0.22, 0.11), (-0.10, 0.11)], (y, 1.46), n=10)
    rt.pipe(p, HARD, [(-0.16, y, 1.56), (-0.16, y, 2.10), (-0.55, y, 2.10), (-0.55, y - 0.20, 2.10)], 0.04, n=6)
    loop = [(0.40 + 0.26 * math.cos(math.tau * k / 14), y - 0.16 + 0.03 * (k // 14), 1.80 + 0.26 * math.sin(math.tau * k / 14))
            for k in range(15)]
    lib.sweep(p, COIL, loop, 0.045, n=6)
    lib.sweep(p, COIL, [(-0.10, y, 1.46), (0.20, y - 0.05, 1.42), (0.40, y - 0.15, 1.55)], 0.045, n=6)
    box(p, FRAME, 0.34, 0.46, y0, y - 0.14, 2.02, 2.08)
    for s in (-1, 1):
        swing_door(p, "DoorRight" if s > 0 else "DoorLeft", s, y1, z0 + 0.004, z1 - 0.004, COVER, rods=False, hw=x, swing=120.0)


def milk_tanker(name="RS_Trailer_Tanker_02"):
    """A 12.5 m round stainless milk tank with a pump cabinet at the back.

    Color sections (swatch: section name): metal_galv: Tank and cabinet; office_grey: Lid and cabinet doors; siding_grey:
    Bands; grey_suit: Pump; black_b: Milk hose; office_dark: Hose tubes; fur_grey: Ladder; grey_cat: Rear sill; metal_dark:
    Frame; black_c: Leg sleeves; rock: Inner legs; beard_grey: Rims and hubs; rubber: Tires; hair_grey: Pipes and hinges;
    concrete: Catwalk; rubber_b: Mud flaps; orange_cat: Marker lamps; label_red: Tail lamps; food_orange: Turn lamps;
    label_white: License plate; shadow: Openings.
    """
    p = props_lib.Prop(name)
    y_nose, y_end = -6.25, 6.25
    cz, r = 2.46, 1.05
    tank(p, GALV, y_nose, y_end - 0.30, cz, r, r)
    for y in (-4.9, -1.6, 1.7, 5.0):
        rt.turned(p, RODS, "y", [(y - 0.07, r + 0.012), (y + 0.07, r + 0.012)], (0.0, cz), n=20)
    manhole(p, 1, -0.2, cz + r, radius=0.30)
    for s in (-1, 1):
        box(p, SKIRT, s * 0.36, s * 0.60, -1.3, 1.0, cz + r - 0.22, cz + r + 0.015)
    _side_ladder(p, 0.75, r, cz)
    _pump_cabinet(p, y_end - 0.30)
    _tank_gear(p, y_nose, y_end, (y_end - 3.05, y_end - 1.75), (-3.4, -0.6, 2.2, y_end - 2.4), 1.46)
    _hose_tubes(p, -2.2, 0.4, 0.98, 1.12, (-1.8, 0.0))
    return p


# ===== flatbed ====================================================================================================================
def _flat_deck(p, y_nose, y_end, top):
    """The plank deck in its steel frame with stake pockets."""
    planks = [(SEAM, rect(-1.09 + 0.31 * k, y_nose + 0.14, -1.07 + 0.31 * k, y_end - 0.10)) for k in range(1, 8)]
    top_face(p, PLANK, rect(-1.22, y_nose + 0.08, 1.22, y_end - 0.04), top - 0.10, top, planks)
    for s in (-1, 1):
        box(p, BLUE, s * 1.21, s * HALF, y_nose, y_end, top - 0.16, top + 0.012)
        for k in range(10):
            y = y_nose + 0.6 + 1.48 * k
            box(p, TRIM, s * (HALF - 0.006), s * (HALF + 0.035), y - 0.07, y + 0.07, top - 0.13, top - 0.02)
            box(p, VOIDS, s * (HALF + 0.002), s * (HALF + 0.028), y - 0.045, y + 0.045, top - 0.021, top - 0.016)
        for y in (y_nose + 0.1, y_end - 0.1):
            marker(p, s, HALF, y, top - 0.08)
    box(p, BLUE, -1.22, 1.22, y_nose, y_nose + 0.09, top - 0.16, top + 0.012)


def _headboard(p, y_nose, top):
    for x in (-1.20, -0.4, 0.4, 1.20):
        box(p, TRIM, x - 0.04, x + 0.04, y_nose + 0.02, y_nose + 0.10, top, 2.60)
    for z in (1.85, 2.20, 2.55):
        box(p, TRIM, -1.24, 1.24, y_nose + 0.035, y_nose + 0.085, z - 0.07, z + 0.07)


def _pipe_tube(p, x, z, y0, y1, r):
    """A hollow steel pipe, dark inside."""
    outer, inner = kit.oval(x, z, r, r, n=8), kit.oval(x, z, r - 0.03, r - 0.03, n=8)
    kit.skin(p, [kit.ring("y", y0, outer), kit.ring("y", y1, outer), kit.ring("y", y1, inner), kit.ring("y", y0, inner)],
             [RODS, RODS, VOIDS, RODS], loop=True)


PIPE_R = 0.26


def _pipe_stack(top):
    """The centers and rows (x, z, row) of a pyramid of pipes on the timbers, bottom row first."""
    base = top + 0.12 + PIPE_R * math.cos(math.pi / 8)
    step, rise = 2 * PIPE_R * 0.999, PIPE_R * math.sqrt(3) * 0.90
    return [((k - (n - 1) / 2) * step, base + row * rise, row) for row, n in enumerate((4, 3, 2)) for k in range(n)]


def _strap_path(top):
    """The line (x, z) a strap takes from one deck edge to the other: taut over the corners of the outer pipes."""
    ends = [(-HALF - 0.004, top + 0.013), (HALF + 0.004, top + 0.013)]
    corners = [(u, w - 0.006) for x, z, _ in _pipe_stack(top) for u, w in kit.oval(x, z, PIPE_R, PIPE_R, n=8)]
    hull = []
    for x, z in sorted(ends + [c for c in corners if c[1] > top + 0.2]):
        while len(hull) > 1 and ((hull[-1][0] - hull[-2][0]) * (z - hull[-2][1])
                                 - (hull[-1][1] - hull[-2][1]) * (x - hull[-2][0])) >= -1e-9:
            hull.pop()
        hull.append((x, z))
    return hull


def _load(p, y_nose, y_end, top):
    """The load on its own: timbers, wedges, nine pipes and the straps over them."""
    y0, y1 = y_nose + 1.6, y_end - 1.6
    straps = [y0 + 0.9, (y0 + y1) / 2, y1 - 0.9]
    path = _strap_path(top)
    with p.part("Load", pivot=(0.0, 0.0, top), kind=SLIDE, axis="z", limit=0.60):
        for y in (y0 + 0.5, (y0 + y1) / 2 - 0.5, (y0 + y1) / 2 + 0.5, y1 - 0.5):
            box(p, "log", -1.19, 1.19, y - 0.07, y + 0.07, top - 0.0003, top + 0.125)
            for s in (-1, 1):
                end_face(p, SEAM, [(s * 0.97, top + 0.12), (s * 1.17, top + 0.12), (s * 0.97, top + 0.30)], y + 0.055, 0.11, 1)
        for x, z, row in _pipe_stack(top):
            _pipe_tube(p, x, z, y0 + 0.004 * row, y1 - 0.004 * row, PIPE_R)     # unequal ends, so that stacked pipes meet
        for y in straps:
            kit.skin(p, [[V((x, yy, z + rise)) for yy, rise in ((y - 0.05, 0.0), (y + 0.05, 0.0), (y + 0.05, 0.022),
                                                                 (y - 0.05, 0.022))] for x, z in path], STRAP)


def _winches(p, y_nose, y_end, top):
    y0, y1 = y_nose + 1.6, y_end - 1.6
    for y in (y0 + 0.9, (y0 + y1) / 2, y1 - 0.9):
        for s in (-1, 1):
            rt.turned(p, FRAME, "y", [(y - 0.08, 0.05), (y + 0.08, 0.05)], (s * 1.245, top - 0.20), n=6)
            rt.turned(p, RODS, "y", [(y - 0.11, 0.075), (y - 0.08, 0.075)], (s * 1.245, top - 0.20), n=8)
            box(p, STRAP, s * (HALF - 0.004), s * (HALF + 0.012), y - 0.05, y + 0.05, top - 0.19, top + 0.008)


def flatbed(name="RS_Trailer_Flatbed_01"):
    """A 14.6 m flatbed with a headboard and a strapped load of pipe.

    Color sections (swatch: section name): truck_blue: Side rails; wood_light: Deck planks; wood_dark: Seams and wedges;
    office_grey: Headboard and pockets; siding_grey: Pipes and winch drums; log: Timbers; paint_yellow: Straps; grey_cat: Rear
    sill; metal_dark: Frame; black_c: Leg sleeves; rock: Inner legs; beard_grey: Rims and hubs;
    rubber: Tires; hair_grey: Kingpin; rubber_b: Mud flaps; orange_cat: Marker lamps; label_red: Tail lamps; food_orange: Turn
    lamps; label_white: License plate; shadow: Openings.
    """
    p = props_lib.Prop(name)
    y_nose, y_end, top = -7.30, 7.30, 1.50
    yk = y_nose + KING_BACK
    _flat_deck(p, y_nose, y_end, top)
    _headboard(p, y_nose, top)
    _winches(p, y_nose, y_end, top)
    _load(p, y_nose, y_end, top)
    coupler(p, yk)
    box(p, FRAME, -0.55, 0.55, yk - 0.45, yk + 0.60, 1.22, top - 0.09)
    rails(p, yk + 0.55, y_end - 0.10, z0=1.20, z1=1.41, crosses=(yk + 1.8, yk + 3.6, yk + 5.4, y_end - 4.2))
    for s in (-1, 1):
        box(p, FRAME, s * RAIL_X[0], s * RAIL_X[1], yk + 3.2, y_end - 4.0, 0.95, 1.21)
        box(p, FRAME, s * RAIL_X[0], s * RAIL_X[1], y_end - 4.01, y_end - 0.10, 0.95, 1.21)
    legs(p, yk + 3.4)
    bogie(p, (y_end - 2.75, y_end - 1.45))
    flaps(p, y_end - 0.70)
    underride(p, y_end)
    rear_sill(p, y_end, z0=1.10, z1=top - 0.161, color=SILL)
    return p


# ===== gooseneck stock trailer ====================================================================================================
S_HALF, S_NOSE, S_STEP, S_END = 0.90, -3.25, -1.60, 3.25
S_FLOOR, S_NECK, S_TOP = 0.62, 1.45, 2.36
S_R = 0.36


def _stock_shell(p):
    """The slatted box and the solid nose over the neck."""
    wall_shell(p, S_NOSE, S_STEP, 0.35, [S_NECK - 0.14, S_NECK + 0.10, 1.90, 2.05, S_TOP],
               [FRAME, SIDE, BLUE, SIDE], lining=TRIM, half=S_HALF, thick=0.04)
    top_face(p, "wood_grey", nose_path(S_HALF - 0.03, S_NOSE + 0.03, S_STEP, 0.32), S_NECK - 0.10, S_NECK)
    top_face(p, "wood_grey", rect(-S_HALF + 0.01, S_STEP - 0.03, S_HALF - 0.01, S_END - 0.004), S_FLOOR - 0.09, S_FLOOR)
    box(p, FRAME, -S_HALF + 0.02, S_HALF - 0.02, S_STEP - 0.025, S_STEP + 0.02, S_FLOOR - 0.01, S_NECK - 0.09)
    for s in (-1, 1):
        side_face(p, SIDE, rect(S_STEP, S_FLOOR - 0.12, S_END, 1.28), s * S_HALF, 0.04, s)
        for z0, z1, color in ((1.42, 1.58, SIDE), (1.74, 1.90, BLUE), (2.06, 2.14, SIDE), (2.26, S_TOP, SIDE)):
            side_face(p, color, rect(S_STEP, z0, S_END - 0.01, z1), s * (S_HALF - 0.008), 0.018, s)
        for k in range(5):
            y = S_STEP + 0.03 + (S_END - S_STEP - 0.07) * k / 4
            box(p, TRIM, s * (S_HALF - 0.034), s * (S_HALF + 0.004), y - 0.035, y + 0.035, S_FLOOR - 0.02, S_TOP - 0.004)
        marker(p, s, S_HALF, S_NOSE + 0.5, S_TOP - 0.06)
        marker(p, s, S_HALF - 0.008, S_END - 0.3, S_TOP - 0.06)
    top_face(p, ROOF, nose_path(S_HALF - 0.012, S_NOSE + 0.012, S_END, 0.34), S_TOP - 0.01, S_TOP + 0.05)


def _stock_wheels(p):
    """Tandem single wheels outside the box under rounded fenders."""
    axles = (0.55, 1.40)
    for name, y in zip(("F", "R"), axles):
        rt.turned(p, FRAME, "x", [(-0.9202, 0.045), (0.9202, 0.045)], (y, S_R), n=6)
        box(p, FRAME, -0.55, 0.55, y - 0.04, y + 0.04, S_R, S_FLOOR - 0.08)
        for s, side in SIDES:
            with p.part(f"Wheel_{name}{side}", pivot=(s * 1.02, y, S_R), kind="spin", axis="x", limit=360.0):
                rt.wheel_face(p, s * 0.92, s * 1.11, s, y, S_R, S_R, 0.23, 0.03)
    outline = [(0.08, 0.40), (0.16, 0.74), (0.34, 0.83), (1.61, 0.83), (1.79, 0.74), (1.87, 0.40), (1.79, 0.40), (1.70, 0.66),
               (1.58, 0.76), (0.37, 0.76), (0.25, 0.66), (0.16, 0.40)]
    for s in (-1, 1):
        rt.side_prism(p, FRAME, outline, s * (S_HALF - 0.01), s * 1.14)


def _gooseneck(p):
    """The coupler tube under the neck with its ball socket, and the jack legs that wind up."""
    y = -2.55
    rt.turned(p, FRAME, "z", [(1.05, 0.085), (S_NECK - 0.09, 0.085)], (0.0, y), n=8)
    rt.turned(p, HARD, "z", [(0.93, 0.07), (0.97, 0.095), (1.06, 0.095)], (0.0, y), n=8)
    rt.turned(p, VOIDS, "z", [(0.922, 0.045), (0.94, 0.045)], (0.0, y), n=8)
    p.slot("GooseneckBall", (0.0, y, 0.95), (0.12, 0.12, 0.12))
    for s in (-1, 1):
        x = s * 0.66
        outer, inner = rect(x - 0.055, -1.95, x + 0.055, -1.84), rect(x - 0.036, -1.931, x + 0.036, -1.859)
        kit.skin(p, [kit.ring("z", 0.62, outer), kit.ring("z", S_NECK - 0.09, outer), kit.ring("z", S_NECK - 0.09, inner),
                     kit.ring("z", 0.62, inner)], FRAME, loop=True)
    with p.part("Legs", pivot=(0.0, -1.895, 0.6), kind=SLIDE, axis="z", limit=0.36):
        for s in (-1, 1):
            x = s * 0.66
            box(p, INNER, x - 0.0362, x + 0.0362, -1.9312, -1.8588, 0.04, 0.98)
            vertical(p, LEGS, rect(x - 0.11, -2.005, x + 0.11, -1.785), 0.0, 0.05)


def _center_gate(p, y):
    px = -S_HALF + 0.085
    z0, z1 = S_FLOOR + 0.06, 1.95
    for z in (z0 + 0.15, z1 - 0.15):
        rt.pin(p, (px, y, z), "z", z - 0.07, z + 0.07)
        box(p, FRAME, -S_HALF + 0.02, px, y - 0.01, y + 0.01, z - 0.082, z - 0.068)
    with p.part("Gate", pivot=(px, y, z0), kind=HINGE, axis="z", limit=90.0):
        for z in (z0 + 0.15, z1 - 0.15):
            rt.turned(p, HARD, "z", [(z - 0.055, 0.019), (z + 0.055, 0.019)], (px, y), n=8)
        for x in (px + 0.02, 0.05, S_HALF - 0.066):
            box(p, GALV, x - 0.02, x + 0.02, y - 0.010, y + 0.010, z0, z1)
        for k in range(4):
            z = z0 + 0.12 + 0.36 * k
            box(p, GALV, px + 0.01, S_HALF - 0.066, y - 0.008, y + 0.008, z - 0.03, z + 0.03)


def _stock_door(p):
    """The full rear gate on the right post with a half that slides open inside it."""
    y = S_END
    z0, z1 = S_FLOOR, 2.24
    px, py = S_HALF + 0.02, y + 0.06
    for z in (z0 + 0.2, z1 - 0.2):
        rt.pipe(p, FRAME, [(S_HALF - 0.006, y - 0.012, z), (px, py, z)], 0.007, n=4)
        rt.pin(p, (px, py, z), "z", z - 0.07, z + 0.07)
    edge = -S_HALF + 0.045
    with p.part(DOOR, pivot=(px, py, z0), kind=HINGE, axis="z", limit=-250.0):
        for z in (z0 + 0.2, z1 - 0.2):
            rt.turned(p, HARD, "z", [(z - 0.055, 0.0195), (z + 0.055, 0.0195)], (px, py), n=8)
            box(p, TRIM, px - 0.09, px - 0.012, y + 0.036, y + 0.062, z + 0.015, z + 0.05)
        _gate_frame(p, edge, px - 0.035, y, z0, z1)
    with p.part("SlideDoor", pivot=(edge, y + 0.05, z0), kind=SLIDE, axis="x", limit=0.74, on="Door"):
        _slide_panel(p, edge, y, z0, z1)


def _gate_frame(p, x0, x1, y, z0, z1):
    """The rear gate's frame: the left half open behind the slider, the right half barred."""
    for low, high in ((z0, z0 + 0.09), (z1 - 0.09, z1)):
        box(p, TRIM, x0, x1, y + 0.004, y + 0.040, low, high)
    for x in (x0 + 0.03, 0.0, x1 - 0.03):
        box(p, TRIM, x - 0.03, x + 0.03, y + 0.006, y + 0.038, z0 + 0.05, z1 - 0.05)
    box(p, SIDE, 0.02, x1 - 0.02, y + 0.008, y + 0.036, z0 + 0.08, 1.30)
    for k in range(3):
        z = 1.50 + 0.25 * k
        box(p, SIDE, 0.02, x1 - 0.02, y + 0.012, y + 0.030, z - 0.055, z + 0.055)


def _slide_panel(p, x0, y, z0, z1):
    """The barred half that runs sideways on the back of the gate frame."""
    a, b = x0 + 0.004, -0.02
    for x in (a + 0.025, b - 0.025):
        box(p, BLUE, x - 0.025, x + 0.025, y + 0.040, y + 0.064, z0 + 0.02, z1 - 0.02)
    for low, high in ((z0 + 0.02, z0 + 0.62), (z1 - 0.42, z1 - 0.30), (z1 - 0.62, z1 - 0.52), (z1 - 0.12, z1 - 0.02)):
        box(p, BLUE, a + 0.02, b - 0.02, y + 0.044, y + 0.060, low, high)
    box(p, FRAME, b - 0.10, b - 0.06, y + 0.058, y + 0.085, 1.08, 1.22)


def stock(name="RS_Trailer_Stock_01"):
    """A small gooseneck stock trailer for a pickup.

    Color sections (swatch: section name): enamel_white: Side walls and bars; truck_blue: Stripe and slide gate; porcelain: Roof;
    office_grey: Posts and gate frame; wood_grey: Floors; metal_dark: Frame and fenders; metal_galv: Center gate; rock: Jack
    legs; black_c: Jack shoes; beard_grey: Rims and hubs; rubber: Tires; hair_grey: Hinges and coupler; orange_cat: Marker lamps;
    label_red: Tail lamps; food_orange: Turn lamps; label_white: License plate; shadow: Openings.
    """
    p = props_lib.Prop(name)
    _stock_shell(p)
    _stock_wheels(p)
    _gooseneck(p)
    _center_gate(p, 0.55)
    for s in (-1, 1):
        box(p, TRIM, s * (S_HALF - 0.05), s * (S_HALF + 0.002), S_END - 0.07, S_END + 0.002, S_FLOOR - 0.10, S_TOP - 0.004)
    box(p, TRIM, -S_HALF + 0.04, S_HALF - 0.04, S_END - 0.07, S_END - 0.002, 2.25, S_TOP)
    box(p, FRAME, -S_HALF + 0.004, S_HALF - 0.004, S_END - 0.10, S_END + 0.0035, S_FLOOR - 0.20, S_FLOOR - 0.005)
    _stock_door(p)
    tail_lamps(p, S_END, S_FLOOR - 0.105, outer=0.78)
    return p


MODELS = {"RS_Trailer_Reefer_01": reefer, "RS_Trailer_Dry_01": dry_van, "RS_Trailer_Cattle_01": cattle,
          "RS_Trailer_Tanker_01": fuel_tanker, "RS_Trailer_Tanker_02": milk_tanker, "RS_Trailer_Flatbed_01": flatbed,
          "RS_Trailer_Stock_01": stock}
COUPLED = {"RS_Trailer_Stock_01": ((DOOR, "SlideDoor"),), "RS_Trailer_Reefer_01": (("DoorRight", "VentDoor"),)}

if __name__ == "__main__":
    lib.run(MODELS, "Road")
