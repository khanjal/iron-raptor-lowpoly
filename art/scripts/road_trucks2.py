"""Highway tractors 2 and 3 (docs/assets/briefs/roadside.md, group G): the flat-nosed cab-over and the 1950s day cab.

Faces -Y, wheels on the road, 1 unit = 1 m, the driver at +X. Built by road_build.py. The cabs come from road_cabs.py, the running
gear from road_trucks.py; the fifth-wheel plate is at the same height as on RS_SemiTruck_01.

RS_SemiTruck_02, parts (size in m, where, what carries them):
  part            size (w x d x h)      where (y from - to, z)        attaches to
  bumper          2.44 x 0.18 x 0.42    -3.05..-2.87, 0.46..0.88      irons on the rail ends
  frame rails     0.07 x 5.89 x 0.28    -2.90..2.99, 0.74..1.02       cross members, the axles' springs
  Cab (part)      2.40 x 2.36 x 2.22    -2.98..-0.62, 0.98..3.20      hinge pin on two irons at y -2.945, z 0.96
  grille          1.40 x 0.03 x 0.84    -3.01, 1.20..2.04             the cab's face
  Door_FL, FR     0.06 x 1.06 x 1.46    -2.85..-1.79, 1.40..2.80      pins on the cab, ride with it
  bunk            2.28 x 0.74 x 0.55    -1.40..-0.68, floor 1.45      cab floor and walls
  engine          0.75 x 1.35 x 0.71    -2.70..-1.35, 0.62..1.33      two mounts a side on the rails
  wheels          r 0.52                steer y -2.03, drive 1.20/2.40   spindles and axle tubes
  fuel tanks      r 0.30 x 1.15         -1.40..-0.25, 0.38..0.98      straps and irons on the rails
  stack           r 0.075 x 2.40        y -0.45, x -0.80, 0.62..3.02  exhaust pipe and an iron on the rail
  fifth wheel     0.96 x 1.08 x 0.17    1.53..2.61, top 1.19          angle plate on the rails

RS_SemiTruck_03, parts (size in m, where, what carries them):
  part            size (w x d x h)      where (y from - to, z)        attaches to
  frame rails     0.07 x 6.54 x 0.26    -2.98..3.56, 0.70..0.96       cross members, the axles' springs
  cab             1.96 x 1.45 x 1.60    -1.05..0.40, 0.97..2.57       floor on the rails' body mounts
  wheels          r 0.50                steer y -2.40, drive 2.50     spindles and axle tubes
  fuel tank       r 0.27 x 1.22         0.52..1.74, 0.39..0.93        straps and irons on the rails
  stack           r 0.075 x 2.16        y 0.62, x -0.80, 0.56..2.72   exhaust pipe and an iron on the rail
  lines post      r 0.025 x 0.98        y 0.52, x 0.22, 0.98..1.96    deck plate
  fifth wheel     0.96 x 1.08 x 0.17    1.93..3.01, top 1.19          angle plate on the rails
Behind each cab nothing above 1.15 is nearer than 1.65 to the pin, so a coupled trailer turns 90 degrees.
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
import fresh_vehicles as fv  # noqa: E402
import road_cabs as rc  # noqa: E402
import road_trucks as rt  # noqa: E402

box, pipe = rt.box, rt.pipe
FIFTH = "FifthWheel"
FENDER_LIP, DECK = "shoe_black", "grey_cat"
ELECTRIC, TOOLBOX = "tash_black", "shingle"


def _coupling(p, y):
    rt.fifth_wheel(p, y)
    fv.mark(p, rt.SLOTS, FIFTH, (0.0, y, rt.FIFTH_TOP), (0.96, 0.96, 0.10))


def _lines(p, y_post, y_rest, deck=1.047, top=2.14):
    """Three air and electric lines from a post behind the cab to their rest on the deck plate."""
    x = 0.22
    pipe(p, rt.HARDWARE, [(x, y_post, deck - 0.007), (x, y_post, top)], 0.025)
    box(p, rt.DARK, x - 0.19, x + 0.19, y_post - 0.022, y_post + 0.022, top - 0.015, top + 0.02)
    for k, color in enumerate(("cap_red", "label_blue", ELECTRIC)):
        u = x - 0.16 + 0.16 * k
        rt._coil_line(p, color, (u, y_post, top), (u, y_rest, deck + 0.043))
    box(p, rt.DARK, x - 0.20, x + 0.20, y_rest - 0.07, y_rest + 0.07, deck - 0.002, deck + 0.058)


def _tandem(p, first, second):
    """Two drive axles with air springs, walking beams and the shafts between them."""
    for y in (first, second):
        rt.drive_axle(p, y)
        box(p, rt.SPRING, -0.535, 0.535, y - 0.09, y + 0.09, 0.65, 0.755)
    for s in (-1, 1):
        box(p, rt.DARK, s * 0.43, s * 0.54, first - 0.22, second + 0.22, 0.58, 0.665)
    pipe(p, rt.SPRING, [(0.0, first + 0.10, 0.54), (0.0, second - 0.10, 0.54)], 0.058)


def _deck(p, y0, y1):
    """The walking plate over the rails behind a cab, a battery box on each side under it."""
    box(p, DECK, -0.45, 0.45, y0, y1, 1.018, 1.047)
    for s in (-1, 1):
        box(p, DECK, s * (rt.RAIL_OUT - 0.002), s * 1.10, y0, y1, 0.50, 0.92)
        box(p, rt.DARK, s * (rt.RAIL_OUT - 0.003), s * 1.11, y0 - 0.01, y1 + 0.01, 0.915, 0.96)


# ===== 02: the flat-nosed cab-over =================================================================================================
CAB2 = rc.Cab(x=1.20, front=-2.98, back=-0.62, floor=1.45, body="truck_blue", stripe="paint_white", band=(1.62, 1.78))
STEER2, DRIVE2 = -2.03, (1.20, 2.40)
TIP2 = (0.0, CAB2.front + 0.035, 0.96)


def _grille2(p, c):
    """The big square grille: a chrome surround with cut corners, a dark core, level bars and a center post."""
    y = c.front
    outer = [(-0.70, 1.26), (-0.64, 1.18), (0.64, 1.18), (0.70, 1.26), (0.70, 1.98), (0.64, 2.06), (-0.64, 2.06), (-0.70, 1.98)]
    inner = [(-0.62, 1.29), (-0.59, 1.26), (0.59, 1.26), (0.62, 1.29), (0.62, 1.95), (0.59, 1.98), (-0.59, 1.98), (-0.62, 1.95)]
    rt.slab_face(p, rt.CHROME, outer, lambda u, v: (u, y - 0.035, v), (0, -1, 0), (0, 0.037, 0), [(None, inner)])
    rt.front_prism(p, rt.VOIDS, [(-0.63, 1.252), (0.63, 1.252), (0.63, 1.988), (-0.63, 1.988)], y - 0.012, y + 0.002)
    for k in range(5):
        z = 1.355 + 0.132 * k
        box(p, rt.CHROME, -0.625, 0.625, y - 0.026, y - 0.008, z, z + 0.04)
    box(p, rt.CHROME, -0.025, 0.025, y - 0.03, y - 0.01, 1.255, 1.985)


def _face2(p, c):
    """The lower face, the side skirts with their wheel arches, headlamps and the steps' lips."""
    y = c.front
    box(p, c.body, -c.wall - 0.001, c.wall + 0.001, y + 0.0009, y + 0.07, 0.98, c.low + 0.0008)
    arc = [(STEER2 + dy, 0.52 + math.sqrt(0.36 - dy * dy)) for dy in (-0.385, -0.28, -0.15, 0.0, 0.15, 0.28, 0.385)]
    rear = c.door1 + 0.12
    outline = [(y, c.low + 0.002), (y, 0.98)] + arc + [(rear, 0.98), (rear, c.low + 0.002)]
    for s in (-1, 1):
        rt.side_prism(p, c.body, outline, s * c.wall, s * c.x)
        box(p, c.body, s * c.wall, s * c.x, rear - 0.002, c.back - 0.002, 1.12, c.low + 0.002)
        pipe(p, FENDER_LIP, [(s * c.x, yy, z) for yy, z in [(arc[0][0] - 0.02, 0.985)] + arc + [(arc[-1][0] + 0.02, 0.985)]], 0.028)
        pod = [(0.76, 1.03), (0.80, 1.00), (1.12, 1.00), (1.16, 1.03), (1.16, 1.21), (1.12, 1.24), (0.80, 1.24), (0.76, 1.21)]
        rt.front_prism(p, rt.CHROME, [(s * x, z) for x, z in pod], y - 0.04, y + 0.002)
        for x in (0.87, 1.05):
            rt.lamp(p, rt.LAMP, "y", y - 0.066, -0.028, (s * x, 1.12), 0.075)
        box(p, rt.AMBER, s * 0.80, s * 1.12, y - 0.016, y + 0.002, 1.33, 1.39)
    _grille2(p, c)


def _roof2(p, c):
    """Five amber lamps, two air horns and the rounded deflector."""
    for x in (-0.86, -0.43, 0.0, 0.43, 0.86):
        rt.side_prism(p, rt.AMBER, [(c.front + 0.19, c.top - 0.002), (c.front + 0.29, c.top - 0.002), (c.front + 0.27, c.top + 0.06),
                                    (c.front + 0.21, c.top + 0.06)], x - 0.045, x + 0.045)
    for s in (-1, 1):
        x = s * 0.55
        rt.turned(p, rt.HORN, "y", [(c.front + 0.40, 0.07), (c.front + 0.98, 0.028)], (x, c.top + 0.095), n=6)
        rt.lamp(p, rt.VOIDS, "y", c.front + 0.39, -0.016, (x, c.top + 0.095), 0.054)
        box(p, rt.HORN, x - 0.022, x + 0.022, c.front + 0.66, c.front + 0.76, c.top - 0.002, c.top + 0.08)
    low = [(-0.98, c.front + 1.10), (0.98, c.front + 1.10), (0.98, c.back - 0.03), (-0.98, c.back - 0.03)]
    high = [(-0.80, c.front + 1.75), (0.80, c.front + 1.75), (0.80, c.back - 0.14), (-0.80, c.back - 0.14)]
    fv.hexa(p, c.body, [(x, yy, c.top - 0.002) for x, yy in low], [(x, yy, 3.20) for x, yy in high])


def _sleeper2(p, c):
    """The narrow bunk across the back, a curtain at each side and the engine's hump between the seats."""
    y0, y1, wall = c.back - 0.78, c.back - 0.058, c.wall
    box(p, rt.FRAME_WOOD, -wall - 0.0006, wall + 0.0006, y0 + 0.015, y1, c.floor - 0.001, c.floor + 0.40)
    box(p, rt.DOOR_WOOD, -0.55, 0.55, y0 + 0.003, y0 + 0.02, c.floor + 0.08, c.floor + 0.32)
    rt.side_prism(p, rt.MATTRESS, [(y0, c.floor + 0.398), (y0, c.floor + 0.51), (y0 + 0.04, c.floor + 0.54), (y1, c.floor + 0.54),
                                   (y1, c.floor + 0.398)], -wall + 0.004, wall - 0.004)
    rt.side_prism(p, rt.BLANKET, [(y0 - 0.012, c.floor + 0.41), (y0 - 0.012, c.floor + 0.535), (y0 + 0.025, c.floor + 0.565),
                                  (y1 - 0.002, c.floor + 0.565), (y1 - 0.002, c.floor + 0.538), (y0 + 0.034, c.floor + 0.538),
                                  (y0 + 0.006, c.floor + 0.51), (y0 + 0.006, c.floor + 0.41)], -wall + 0.002, 0.48)
    rt.front_prism(p, rt.PILLOW, [(0.58, c.floor + 0.538), (1.04, c.floor + 0.538), (1.07, c.floor + 0.58), (1.02, c.floor + 0.65),
                                  (0.60, c.floor + 0.65), (0.55, c.floor + 0.58)], y0 + 0.12, y1 - 0.08)
    fv.mark(p, rt.SLOTS, "Bunk_1", (0.0, (y0 + y1) / 2, c.floor + 0.57), (2.10, 0.68, 0.60), "Cab")
    for s in (-1, 1):
        front = [(wall - 0.18, -0.04), (wall - 0.133, 0.01), (wall - 0.086, -0.04), (wall - 0.04, -0.04), (wall + 0.001, 0.01)]
        yc = y0 - 0.02
        outline = [(s * x, yc + dy) for x, dy in front] + [(s * x, yc + dy + 0.035) for x, dy in reversed(front)]
        rt.plan_prism(p, rt.CURTAIN, outline, c.floor + 0.05, c.roof - 0.008)
        box(p, rt.TIE, s * (wall - 0.19), s * (wall + 0.0005), yc - 0.05, yc + 0.055, c.floor + 0.66, c.floor + 0.72)
    hump = [(c.front + 0.072, c.floor - 0.002), (c.front + 0.072, c.floor + 0.16), (c.front + 0.30, c.floor + 0.22),
            (c.front + 1.20, c.floor + 0.22), (c.front + 1.30, c.floor - 0.002)]
    rt.side_prism(p, rt.CABIN, hump, -0.27, 0.27)


def _cab2(p):
    """The whole cab, tipping forward about its front low edge, with its doors."""
    c = CAB2
    with p.part("Cab", pivot=TIP2, kind=rt.HINGE, axis="x", limit=50.0):
        rt.hinge(p, "x", TIP2, 0.02, 0.92, (-0.38, 0.38), rt.DARK, (0, 0, -1))
        box(p, rt.DARK, -0.455, 0.455, TIP2[1], TIP2[1] + 0.035, TIP2[2], TIP2[2] + 0.03)
        _face2(p, c)
        rc.front_wall(p, c)
        rc.screen(p, c)
        rc.floor_and_roof(p, c)
        rc.back_wall(p, c, half=0.45)
        for s in (-1, 1):
            rc.side(p, c, s, window=(c.door1 + 0.30, c.door1 + 0.78, c.belt + 0.08, c.roof - 0.12))
            rc.door(p, c, s, on="Cab")
            rc.mirror(p, c, s)
        _roof2(p, c)
        rc.interior(p, c, part="Cab", lever_foot=c.floor + 0.22)
        _sleeper2(p, c)


def _bumper2(p):
    outline = [(-1.22, -2.94), (-1.10, -3.05), (1.10, -3.05), (1.22, -2.94), (1.22, -2.87), (-1.22, -2.87)]
    rt.plan_prism(p, rt.CHROME, outline, 0.46, 0.88)
    for s in (-1, 1):
        rt.lamp(p, rt.LAMP, "y", -3.072, -0.028, (s * 0.84, 0.66), 0.08)
        box(p, rt.VOIDS, s * 0.41, s * 0.49, -3.056, -3.045, 0.63, 0.69)
        box(p, rt.DARK, s * 0.41, s * 0.46, -2.875, -2.75, 0.64, 0.745)
    rt.slab_face(p, rt.PLATE, fv.rect(-0.17, 0.17, 0.56, 0.72), lambda u, v: (u, -3.057, v), (0, -1, 0), (0, 0.012, 0),
                 [(rt.CABIN, fv.rect(-0.12, 0.12, 0.62, 0.66))])


def _engine_room2(p):
    """What the tipped cab shows: radiator, engine, gearbox, hoses and the air cleaner's pipe; returns the exhaust's start."""
    rt.radiator(p, -2.84, 0.78, 1.34, half=0.40, fan_z=1.05, fan_r=0.24)
    with fv.tag(p, "engine"):
        outlet = rt.inline_six(p, (0.0, -2.02, 0.62), (1.0, 1.0, 0.70))
    pipe(p, rt.DARK, [(0.0, -2.73, 1.05), (0.0, -2.66, 1.05)], 0.045)
    pipe(p, rt.RUBBER, [(0.22, -2.83, 1.28), (0.18, -2.62, 1.30), (0.06, -2.45, 1.16)], 0.05)
    pipe(p, rt.RUBBER, [(-0.26, -2.83, 0.84), (-0.28, -2.66, 0.82), (-0.16, -2.50, 0.88)], 0.05)
    rt.turned(p, rt.ENGINE, "y", [(-1.385, 0.19), (-0.50, 0.12)], (0.0, 0.89), n=8)
    pipe(p, rt.SPRING, [(0.0, -0.52, 0.89), (0.0, 0.40, 0.76), (0.0, DRIVE2[0] - 0.10, 0.55)], 0.065)
    pipe(p, rt.RUBBER, [(0.30, -1.95, 1.14), (0.52, -1.45, 1.16), (0.80, -0.50, 1.16)], 0.08, n=6)
    return outlet


def _behind_cab2(p, outlet):
    """The exhaust across to its stack on the passenger's side and the air cleaner on the driver's."""
    path = [outlet, (0.48, -1.50, 0.95), (0.53, -1.20, 0.66), (0.53, -0.45, 0.66), (-0.80, -0.45, 0.66)]
    pipe(p, rt.DARK, path, 0.062)
    rt.stack(p, -0.80, -0.45, 0.62, 3.02, guard=(1.55, 2.70))
    box(p, rt.DARK, -0.80, -rt.RAIL_OUT + 0.002, -0.48, -0.42, 0.90, 0.96)
    rt.turned(p, rt.STACK, "z", [(1.05, 0.10), (1.10, 0.15), (1.90, 0.15), (1.99, 0.06)], (0.80, -0.40), n=8)
    box(p, rt.DARK, rt.RAIL_OUT - 0.002, 0.78, -0.43, -0.37, 0.98, 1.08)


def cabover_truck(name="RS_SemiTruck_02"):
    """A flat-nosed cab-over-engine tractor with a narrow sleeper; the whole cab tips forward.

    Color sections (swatch: section name): truck_blue: Cab; paint_white: Stripe; metal_galv: Bumper and grille; office_grey: Fuel
    tanks; siding_grey: Stack and air cleaner; beard_grey: Rims and hubs; hair_grey: Mirrors and handles; concrete: Intake pipes;
    rock: Air horns; grey_cat: Boxes and deck plate; metal_dark: Frame and fifth wheel; black_c: Springs and air tanks; black:
    Window seals; shadow: Vents and slots; rubber: Tires; rubber_b: Hoses and mud flaps; shoe_black: Fender lips; clear_glass:
    Windows; glass: Mirror glass; office_dark: Cab trim; fabric_grey: Seats; enamel_cream: Headliner and linings; screen:
    Instrument panels; black_b: Steering wheel; fabric_mustard: Curtains; leather_brown: Curtain ties; orange_cat: Marker lamps;
    paint_yellow: Headlamps; label_red: Tail lamps; flannel: Gauge needles; label_white: License plates; paper: Gauge faces;
    egg_white: Filters; grey_suit: Engine block; fur_grey: Engine head; gold: Valve covers; rust: Exhaust manifold; wood_grey:
    Turbo and alternator; book_blue: Engine fan; tash_black: Electric line; cap_red: Emergency air line; label_blue: Service air
    line; wood_light: Bunk base; wood_dark: Bunk drawer front; linen: Mattress; fabric_blue: Blanket; porcelain: Pillow.
    """
    fv.FACTS[name] = {"tags": {}}
    p = rt._Truck(name)
    for s, side in rt.SIDES:
        rt.steer_wheel(p, f"Wheel_F{side}", s, STEER2)
    rc.wheel_pairs(p, DRIVE2)
    rt.frame_rails(p, -2.90, 2.99, ((-2.86, 0.74, 0.80), (0.10, 0.93, 1.01), (2.93, 0.76, 1.01)))
    _bumper2(p)
    rc.hinge_irons(p, TIP2, 0.76)
    rt.steer_axle(p, STEER2)
    _behind_cab2(p, _engine_room2(p))
    _tandem(p, *DRIVE2)
    for s in (-1, 1):
        rt.fuel_tank(p, s, -1.40, -0.25)
    _deck(p, -0.10, 0.62)
    _lines(p, 0.0, 0.01)
    _coupling(p, 1.80)
    rc.rear_end(p, 2.99)
    _cab2(p)
    return p


# ===== 03: the 1950s day cab =======================================================================================================
CAB3 = rc.Cab(x=0.98, front=-1.05, back=0.40, floor=1.12, body="tractor_green", stripe="cream", band=(1.50, 1.58), door_len=1.04,
              hip_x=0.46)
STEER3, DRIVE3, R3 = -2.40, 2.50, 0.50
PIN3 = 2.35                                     # the fifth wheel: a coupled trailer turns 90 degrees clear of cab, stack and lines
RAIL3 = (0.70, 0.96)
NOSE0, NOSE1 = -2.898, CAB3.front - 0.0004            # the butterfly hood from the grille shell to the cowl
RIDGE = 1.89
HOOD_FOOT = 1.21                 # the halves' lower edge, above the fenders' crowns
BOARD = "shoe_black"


def _hood_half_width(y):
    return 0.40 + 0.20 * (y - NOSE0) / (NOSE1 - NOSE0)


def _hood_section(y, s):
    """One half of the hood cut across at y: the outer skin from the ridge down, then the inner skin back up."""
    w = _hood_half_width(y)
    outer = [(0.0103, 1.905), (0.45 * w, 1.882), (0.78 * w, 1.815), (0.95 * w, 1.71), (w, 1.62), (w, 1.58), (w, 1.50), (w, 1.43),
             (w, 1.27), (w, HOOD_FOOT)]
    inner = [(w - 0.028, HOOD_FOOT), (w - 0.028, 1.62), (0.95 * w - 0.028, 1.695), (0.78 * w - 0.02, 1.787), (0.45 * w - 0.01, 1.853),
             (0.0103, 1.875)]
    return [V((s * x, y, z)) for x, z in outer + inner]


def _hood_halves(p, c):
    """The two butterfly halves, each hinged on the ridge rod, with stripe and louvers in their sides."""
    slots = [-2.56 + 0.085 * k for k in range(11)]
    stations = [NOSE0] + slots + [NOSE1]
    for s, _side in rt.SIDES:
        with p.part(f"Hood{'Left' if s > 0 else 'Right'}", pivot=(0.0, (NOSE0 + NOSE1) / 2, RIDGE), kind=rt.HINGE, axis="y",
                    limit=-70.0 * s):

            def shade(i, k):
                if k == 5:
                    return c.stripe
                louver = k == 7 and i % 2 == 1 and 0 < i < len(stations) - 2
                return rt.VOIDS if louver else c.body

            rt.faceted(p, [_hood_section(y, s) for y in stations], shade)
            box(p, rt.HARDWARE, s * (_hood_half_width(-1.45) - 0.002), s * (_hood_half_width(-1.45) + 0.022), -1.50, -1.38, 1.24, 1.28)
        for y0, y1 in ((-2.903, -2.894), (CAB3.front - 0.006, CAB3.front + 0.002)):
            rt.pin(p, (s * 0.0125, y0, RIDGE), "y", y0, y1, half=0.0015)
        _apron3(p, c, s)
    box(p, rt.CHROME, -0.010, 0.010, -2.902, c.front + 0.002, 1.880, 1.901)


def _apron3(p, c, s):
    """The fixed skirt under a hood half, on a ledge over the rail."""
    w0, w1 = _hood_half_width(NOSE0), _hood_half_width(NOSE1)
    ledge = [(s * 0.38, NOSE0), (s * w0, NOSE0), (s * w1, NOSE1), (s * 0.44, NOSE1)]
    rt.plan_prism(p, c.body, ledge, RAIL3[1] - 0.005, 0.976)
    wall = [(s * (w0 - 0.028), NOSE0), (s * w0, NOSE0), (s * w1, NOSE1), (s * (w1 - 0.028), NOSE1)]
    rt.plan_prism(p, c.body, wall, 0.975, HOOD_FOOT - 0.002)


def _grille3(p):
    """A tall narrow grille shell, rounded at the top, with upright bars."""
    outer = [(-0.42, 0.86), (0.42, 0.86), (0.42, 1.72), (0.36, 1.85), (0.22, 1.93), (-0.22, 1.93), (-0.36, 1.85), (-0.42, 1.72)]
    inner = [(-0.34, 0.95), (0.34, 0.95), (0.34, 1.69), (0.29, 1.79), (0.18, 1.85), (-0.18, 1.85), (-0.29, 1.79), (-0.34, 1.69)]
    rt.slab_face(p, rt.CHROME, outer, lambda u, v: (u, -2.99, v), (0, -1, 0), (0, 0.09, 0), [(None, inner)])
    rt.front_prism(p, rt.VOIDS, [(x * 1.02, z + (-0.008 if z < 1.2 else 0.008)) for x, z in inner], -2.945, -2.915)
    for k in range(7):
        x = -0.27 + 0.09 * k
        top = 1.86 if abs(x) < 0.19 else 1.86 - (abs(x) - 0.18) * 0.9
        box(p, rt.CHROME, x - 0.014, x + 0.014, -2.982, -2.94, 0.945, top)
    rt.turned(p, rt.CHROME, "z", [(1.925, 0.04), (1.96, 0.05), (1.99, 0.02)], (0.0, -2.945), n=8)


def _headlamps3(p):
    """Two round lamps on short arms from the grille shell."""
    for s in (-1, 1):
        box(p, rt.DARK, s * 0.41, s * 0.58, -2.965, -2.93, 1.34, 1.38)
        rt.turned(p, rt.CHROME, "y", [(-3.05, 0.125), (-2.99, 0.12), (-2.93, 0.06)], (s * 0.66, 1.37), n=10)
        rt.lamp(p, rt.LAMP, "y", -3.075, -0.026, (s * 0.66, 1.37), 0.095, n=8)


def _fender3(p, c, s):
    """A round separate front fender that runs down into the running board."""
    rings = []
    for deg in (8, 30, 52, 74, 96, 118, 140):
        a = math.radians(deg)
        ring = []
        for x, r in ((0.64, 0.665), (0.80, 0.70), (1.03, 0.69), (1.15, 0.655), (1.19, 0.60), (1.19, 0.575), (0.64, 0.575)):
            ring.append(V((s * x, STEER3 - r * math.cos(a), R3 + r * math.sin(a))))
        rings.append(ring)
    tail = [(0.64, 0.70), (0.80, 0.72), (1.03, 0.715), (1.15, 0.69), (1.19, 0.66), (1.19, 0.60), (0.64, 0.60)]
    rings.append([V((s * x, -1.66, z)) for x, z in tail])
    kit.skin(p, rings, c.body)
    box(p, rt.DARK, s * 0.465, s * 0.66, STEER3 - 0.05, STEER3 + 0.05, RAIL3[1] - 0.04, R3 + 0.585)
    box(p, BOARD, s * 0.66, s * 1.185, -1.661, c.back + 0.02, 0.601, 0.66)
    for y in (-1.20, 0.10):
        box(p, rt.DARK, s * 0.465, s * 0.70, y - 0.04, y + 0.04, RAIL3[0] - 0.02, 0.615)
    _toolbox3(p, s)


def _toolbox3(p, s):
    """A tool box on the running board behind the fender: the box, the dark seam under its lid, the lid and a latch."""
    x0, x1, y0, y1 = 0.72, 1.13, -1.60, -1.12
    box(p, TOOLBOX, s * x0, s * x1, y0, y1, 0.655, 0.885)
    box(p, rt.BLK, s * (x0 + 0.01), s * (x1 - 0.01), y0 + 0.01, y1 - 0.01, 0.884, 0.901)
    box(p, TOOLBOX, s * (x0 - 0.004), s * (x1 + 0.008), y0 - 0.008, y1 + 0.008, 0.90, 0.975)
    mid = (y0 + y1) / 2
    box(p, rt.HARDWARE, s * (x1 - 0.001), s * (x1 + 0.022), mid - 0.035, mid + 0.035, 0.83, 0.93)


def _nose3(p, c):
    """Grille, lamps, hood, fenders and the bumper."""
    _grille3(p)
    _headlamps3(p)
    _hood_halves(p, c)
    for s in (-1, 1):
        _fender3(p, c, s)
    outline = [(-1.14, -3.13), (-1.02, -3.22), (1.02, -3.22), (1.14, -3.13), (1.14, -3.09), (-1.14, -3.09)]
    rt.plan_prism(p, rt.CHROME, outline, 0.56, 0.78)
    for s in (-1, 1):
        box(p, rt.DARK, s * 0.41, s * 0.46, -3.095, -2.95, 0.71, 0.77)
    rt.slab_face(p, rt.PLATE, fv.rect(-0.17, 0.17, 0.59, 0.73), lambda u, v: (u, -3.227, v), (0, -1, 0), (0, 0.012, 0),
                 [(rt.CABIN, fv.rect(-0.12, 0.12, 0.64, 0.68))])


def _cab3(p):
    """The rounded day cab: walls, doors, small split screen, crowned roof, visor, lamps and horn."""
    c = CAB3
    rc.front_wall(p, c)
    rc.screen(p, c, post=0.055, inset_top=0.07)
    rc.floor_and_roof(p, c, crown=0.12)
    rc.back_wall(p, c, half=0.34, z0=c.belt + 0.14, z1=c.roof - 0.18)
    for s, _ in rt.SIDES:
        rc.side(p, c, s)
        rc.door(p, c, s)
        rc.mirror(p, c, s, reach=0.23)
    visor = [(c.front - 0.16, c.roof - 0.075), (c.front + 0.10, c.roof + 0.015), (c.front + 0.10, c.roof + 0.045),
             (c.front - 0.16, c.roof - 0.045)]
    rt.side_prism(p, c.stripe, visor, -c.x + 0.05, c.x - 0.05)
    for x in (-0.50, -0.25, 0.0, 0.25, 0.50):
        rt.turned(p, rt.AMBER, "z", [(c.top + 0.02, 0.045), (c.top + 0.10, 0.04), (c.top + 0.135, 0.016)], (x, c.front + 0.34), n=6)
    rt.turned(p, rt.HORN, "y", [(c.front + 0.55, 0.075), (c.front + 1.15, 0.028)], (-0.34, c.top + 0.19), n=6)
    rt.lamp(p, rt.VOIDS, "y", c.front + 0.54, -0.016, (-0.34, c.top + 0.19), 0.058)
    box(p, rt.HORN, -0.362, -0.318, c.front + 0.80, c.front + 0.90, c.top + 0.08, c.top + 0.17)
    rc.interior(p, c)


def _engine_room3(p):
    """What the opened hood halves show; returns the exhaust's start."""
    rt.radiator(p, -2.80, 0.80, 1.68, half=0.32, fan_z=1.20, fan_r=0.26)
    with fv.tag(p, "engine"):
        outlet = rt.inline_six(p, (0.0, -1.98, 0.62), (0.98, 1.0, 0.92))
    pipe(p, rt.DARK, [(0.0, -2.69, 1.20), (0.0, -2.62, 1.20)], 0.045)
    pipe(p, rt.RUBBER, [(0.18, -2.80, 1.66), (0.16, -2.55, 1.62), (0.06, -2.34, 1.40)], 0.045)
    pipe(p, rt.RUBBER, [(-0.22, -2.80, 0.86), (-0.24, -2.60, 0.84), (-0.14, -2.45, 0.90)], 0.045)
    rt.turned(p, rt.ENGINE, "y", [(-1.345, 0.14), (-0.45, 0.11)], (0.0, 0.88), n=8)
    pipe(p, rt.SPRING, [(0.0, -0.47, 0.88), (0.0, 0.50, 0.76), (0.0, DRIVE3 - 0.10, 0.55)], 0.065)
    return outlet


def _chassis3(p):
    rt.frame_rails(p, -2.98, 3.56, ((-2.93, 0.70, 0.76), (0.45, 0.87, 0.95), (3.45, 0.72, 0.95)), z=RAIL3)
    rt.steer_axle(p, STEER3, rail_z=RAIL3[0])
    outlet = _engine_room3(p)
    path = [outlet, (0.48, -1.55, 0.88), (0.53, -1.25, 0.60), (0.53, 0.50, 0.60), (-0.80, 0.62, 0.62)]
    pipe(p, rt.DARK, path, 0.06)
    rt.stack(p, -0.80, 0.62, 0.56, 2.72, guard=(1.30, 2.35))
    box(p, rt.DARK, -0.80, -rt.RAIL_OUT + 0.002, 0.59, 0.65, 0.84, 0.90)
    rt.drive_axle(p, DRIVE3)
    box(p, rt.SPRING, -0.535, 0.535, DRIVE3 - 0.09, DRIVE3 + 0.09, 0.62, 0.72)
    for s in (-1, 1):
        rt.side_prism(p, rt.SPRING, [(DRIVE3 - 0.55, 0.71), (DRIVE3 + 0.55, 0.71), (DRIVE3 + 0.38, 0.59), (DRIVE3 - 0.38, 0.59)],
                      s * 0.42, s * 0.52)
    rt.fuel_tank(p, 1, 0.52, 1.74, x=0.80, z=0.66, radius=0.27, steps=False)
    rt.air_tank(p, -0.72, 0.96, 1.70, 0.62)
    box(p, rt.DARK, -0.74, -rt.RAIL_OUT + 0.002, 1.30, 1.36, 0.70, 0.76)
    box(p, DECK, -0.45, 0.45, 0.50, 1.80, 0.958, 0.987)
    _lines(p, 0.52, 0.54, deck=0.987, top=1.96)
    rc.mounts(p, (-0.90, 0.25), RAIL3[1] - 0.002, CAB3.floor - 0.078)
    rt.fifth_wheel(p, PIN3, rail_top=RAIL3[1])
    fv.mark(p, rt.SLOTS, FIFTH, (0.0, PIN3, rt.FIFTH_TOP), (0.96, 0.96, 0.10))
    rc.rear_end(p, 3.56, z=0.74, flap_x=1.14, flap_top=0.93)


def daycab_truck(name="RS_SemiTruck_03"):
    """A 1950s day cab tractor: round fenders, a tall narrow grille, butterfly hood, visor and roof lamps.

    Color sections (swatch: section name): tractor_green: Cab and fenders; cream: Stripe and visor; metal_galv: Bumper and grille;
    office_grey: Fuel tank; siding_grey: Exhaust stack; beard_grey: Rims and hubs; hair_grey: Mirrors and handles; concrete:
    Intake pipes; rock: Air horn; shoe_black: Running boards; shingle: Tool boxes; grey_cat: Deck plate; metal_dark: Frame and
    fifth wheel; black_c: Springs and air tank; black: Window seals; shadow: Vents and slots; rubber: Tires; rubber_b: Hoses and
    mud flaps; clear_glass: Windows; glass: Mirror glass; office_dark: Cab trim; fabric_grey: Seats; enamel_cream: Headliner and
    linings; screen: Instrument panels; black_b: Steering wheel; orange_cat: Marker lamps; paint_yellow: Headlamps; label_red:
    Tail lamps; flannel: Gauge needles; label_white: License plates; paper: Gauge faces; egg_white: Filters; grey_suit: Engine
    block; fur_grey: Engine head; gold: Valve covers; rust: Exhaust manifold; wood_grey: Turbo and alternator; book_blue: Engine
    fan; tash_black: Electric line; cap_red: Emergency air line; label_blue: Service air line.
    """
    fv.FACTS[name] = {"tags": {}}
    p = rt._Truck(name)
    for s, side in rt.SIDES:
        rt.steer_wheel(p, f"Wheel_F{side}", s, STEER3, r=R3)
    rc.wheel_pairs(p, (DRIVE3,), names="R")
    _chassis3(p)
    _nose3(p, CAB3)
    _cab3(p)
    return p


MODELS = {"RS_SemiTruck_02": cabover_truck, "RS_SemiTruck_03": daycab_truck}
COUPLED = {"RS_SemiTruck_02": [("Cab", "Door_FL"), ("Cab", "Door_FR")]}


if __name__ == "__main__":
    lib.run(MODELS, "Roadside")
