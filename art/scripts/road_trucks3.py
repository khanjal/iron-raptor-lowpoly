"""The wrecker and the fuel truck (docs/assets/briefs/roadside.md, group G): two working trucks on road_cabs.py and road_trucks.py.

Faces -Y, wheels on the road, 1 unit = 1 m, the driver at +X. Built by road_build.py.

RS_TowTruck_01, parts (size in m, where, what carries them):
  part            size (w x d x h)      where (y from - to, z)        attaches to
  push bumper     2.20 x 0.14 x 0.22    -3.25..-3.11, 0.52..0.74      irons on the rail ends
  frame rails     0.07 x 5.79 x 0.22    -3.07..2.72, 0.58..0.80       cross members, the axles' springs
  Hood (part)     2.20 x 1.36 x 0.90    -3.14..-1.78, 0.80..1.68      hinge pin on two irons at y -3.08, z 0.76
  cab             2.12 x 1.53 x 1.65    -1.78..-0.25, 0.83..2.48      body mounts on the rails
  side lockers    0.48 x 1.07 x 0.93    -0.12..0.95, 2.15..2.77       deck and arch box, 0.52..1.45
  deck            1.30 x 2.90 x 0.08    -0.15..2.75, 0.98..1.06       cross members on the rails
  Boom (part)     0.22 x 2.75 x 0.60    0.40..3.15, 1.75..2.45        axle pins between two posts on the deck
  Hook (part)     0.14 x 0.18 x 0.90    at y 3.15, 1.30..2.20         rod in the boom's cable sleeve, rides the boom
  wheel lift      1.80 x 0.80 x 0.34    2.40..3.25, 0.34..0.68        hanger under the rear cross member
  wheels          r 0.46                steer y -2.45, dual y 1.55    spindles and axle tube
  engine          0.75 x 1.08 x 0.73    -2.85..-1.82, 0.52..1.25      mounts on the rails

RS_FuelTruck_01:
  bumper          2.38 x 0.14 x 0.36    -3.80..-3.66, 0.48..0.84      irons on the rail ends
  frame rails     0.07 x 7.42 x 0.26    -3.68..3.74, 0.72..0.98       cross members, the axles' springs
  Hood (part)     2.38 x 1.51 x 1.20    -3.66..-2.15, 0.80..2.00      hinge pin on two irons at y -3.61, z 0.86
  cab             2.30 x 1.47 x 1.66    -2.15..-0.68, 0.99..2.65      body mounts on the rails
  tank            2.28 x 4.12 x 1.52    -0.50..3.62, 1.19..2.71       three saddles on the rails
  walkway rails   1.10 x 3.50 x 0.38    -0.10..3.30, 2.60..2.98       posts on the tank's top
  ladder          0.24 x 0.08 x 1.90    3.68, 1.08..2.98              brackets on the tank's back end
  hose bay        0.67 x 1.10 x 0.76    -0.45..0.65, 0.40..1.16       hangers from the rail; HoseDoor, HoseReel
  valves          0.45 x 0.90 x 0.50    0.75..1.65, 0.62..1.20        pipe from the tank's belly
  wheels          r 0.52                steer y -2.90, dual 1.90/3.05 spindles and axle tubes
  engine          0.75 x 1.22 x 0.91    -3.42..-2.22, 0.62..1.53      mounts on the rails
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
import road_lib  # noqa: E402
import road_trucks as rt  # noqa: E402
import vehicle_lamps as lamp  # noqa: E402

box, pipe = rt.box, rt.pipe
CARGO = "cargo"
BOOM, CABLE, HOOK = "barn_red", "tash_black", "fabric_mustard"
WINCH, LENS = "rock", "porcelain"
WALK, TANKWORK, REEL = "rock", "shingle", "white_b"


# ===== the wrecker ================================================================================================================
TOW = rc.Cab(x=1.06, front=-1.78, back=-0.25, floor=0.98, body="paint_white", stripe="fabric_red", band=(1.36, 1.48), door_len=1.04,
             hip_x=0.50)
TOW_STEER, TOW_DRIVE, TOW_R = -2.45, 1.55, 0.46
TOW_RAIL = (0.58, 0.80)
TOW_HOOD = (0.0, -3.08, 0.84)
TOW_NOSE0, TOW_NOSE1 = -3.12, TOW.front - 0.002
PIVOT_BOOM = (0.0, 0.45, 1.90)
TIP_Y, TIP_Z = 3.05, 2.32


def _tow_section(y, w, top):
    """The blunt hood cut across at y: a squared shell open below."""
    outer = [(-w, 1.04), (-w, 1.36), (-w, 1.48), (-w + 0.02, top - 0.11), (-w + 0.13, top), (0.0, top + 0.015), (w - 0.13, top),
             (w - 0.02, top - 0.11), (w, 1.48), (w, 1.36), (w, 1.04)]
    inner = [(w - 0.035, 1.04), (w - 0.035, top - 0.12), (w - 0.14, top - 0.035), (0.0, top - 0.02), (-w + 0.14, top - 0.035),
             (-w + 0.035, top - 0.12), (-w + 0.035, 1.04)]
    return [V((x, y, z)) for x, z in outer + inner]


def _tow_hood(p, c):
    """The short blunt nose with its wide grille and squared fenders, tipping forward."""
    with p.part("Hood", pivot=TOW_HOOD, kind=rt.HINGE, axis="x", limit=60.0):
        rt.hinge(p, "x", TOW_HOOD, 0.018, 0.92, (-0.38, 0.38), rt.DARK, (0, 0, -1))
        box(p, rt.DARK, -0.455, 0.455, -3.095, -3.055, 0.84, 0.875)
        stations = ((TOW_NOSE0, 0.68, 1.54), (-2.95, 0.72, 1.60), (TOW_NOSE1, 0.76, 1.68))
        rings = [_tow_section(y, w, top) for y, w, top in stations]
        rt.faceted(p, rings, lambda i, k: c.stripe if k in (1, 8) else c.body)
        nose = [(-0.678, 0.86), (0.678, 0.86), (0.678, 1.43), (0.55, 1.535), (-0.55, 1.535), (-0.678, 1.43)]
        rt.front_prism(p, c.body, nose, -3.122, -3.085)
        rt.slab_face(p, rt.CHROME, fv.rect(-0.52, 0.52, 0.98, 1.42), lambda u, v: (u, -3.142, v), (0, -1, 0), (0, 0.022, 0),
                     [(None, fv.rect(-0.46, 0.46, 1.04, 1.36))])
        box(p, rt.VOIDS, -0.47, 0.47, -3.13, -3.121, 1.03, 1.37)
        for k in range(3):
            box(p, rt.CHROME, -0.465, 0.465, -3.14, -3.128, 1.085 + 0.095 * k, 1.12 + 0.095 * k)
        for s in (-1, 1):
            _tow_fender(p, c, s)


def _tow_fender(p, c, s):
    """A flat-topped fender with a squared arch, a lamp in its front."""
    arch = ((-1.93, 0.80), (-2.07, 0.95), (-2.25, 1.02), (-2.45, 1.035), (-2.65, 1.02), (-2.83, 0.95), (-2.97, 0.80))
    outline = [(-3.14, 0.80), (-3.14, 1.09), (-3.02, 1.17), (-1.92, 1.17), (-1.80, 1.07), (-1.80, 0.80)] + list(arch)
    rt.side_prism(p, c.body, outline, s * 0.655, s * 1.095)
    pipe(p, rt.BLK, [(s * 1.095, y, z) for y, z in arch], 0.026)
    box(p, rt.CHROME, s * 0.76, s * 1.04, -3.155, -3.138, 0.89, 1.08)
    box(p, rt.LAMP, s * 0.79, s * 0.93, -3.165, -3.154, 0.92, 1.05)
    box(p, rt.AMBER, s * 0.95, s * 1.01, -3.165, -3.154, 0.92, 1.05)


def _tow_engine(p):
    rt.radiator(p, -3.0, 0.74, 1.34, half=0.40, fan_z=1.02, fan_r=0.24, ear_z=0.74)
    with fv.tag(p, "engine"):
        outlet = rt.inline_six(p, (0.0, -2.32, 0.52), (0.99, 0.80, 0.72))
    pipe(p, rt.DARK, [(0.0, -2.89, 1.02), (0.0, -2.83, 1.02)], 0.045)
    pipe(p, rt.RUBBER, [(0.22, -2.99, 1.30), (0.18, -2.80, 1.30), (0.06, -2.64, 1.12)], 0.045)
    rt.turned(p, rt.ENGINE, "y", [(-1.83, 0.13), (-0.95, 0.10)], (0.0, 0.74), n=8)
    pipe(p, rt.SPRING, [(0.0, -0.97, 0.74), (0.0, TOW_DRIVE - 0.10, 0.50)], 0.06)
    return outlet


def _tow_chassis(p):
    rt.frame_rails(p, -3.07, 2.75, ((-3.02, 0.58, 0.64), (0.45, 0.72, 0.79), (2.66, 0.62, 0.79)), z=TOW_RAIL)
    for s in (-1, 1):
        box(p, rt.DARK, s * 0.41, s * 0.46, -3.13, -3.04, 0.62, 0.70)
    rt.plan_prism(p, rt.CHROME, [(-1.10, -3.17), (-0.98, -3.25), (0.98, -3.25), (1.10, -3.17), (1.10, -3.11), (-1.10, -3.11)], 0.52, 0.74)
    rt.slab_face(p, rt.PLATE, fv.rect(-0.17, 0.17, 0.56, 0.70), lambda u, v: (u, -3.257, v), (0, -1, 0), (0, 0.012, 0),
                 [(rt.CABIN, fv.rect(-0.12, 0.12, 0.61, 0.65))])
    rc.hinge_irons(p, TOW_HOOD, 0.70)
    rt.steer_axle(p, TOW_STEER, x_hub=0.81, rail_z=TOW_RAIL[0])
    outlet = _tow_engine(p)
    pipe(p, rt.DARK, [outlet, (0.46, -1.95, 0.80), (0.50, -1.70, 0.48), (0.50, 0.70, 0.48)], 0.055)
    rt.turned(p, rt.STACK, "y", [(-0.20, 0.09), (0.55, 0.09)], (0.50, 0.48), n=6)
    box(p, rt.DARK, 0.45, 0.50, 0.30, 0.36, 0.50, 0.60)
    rt.drive_axle(p, TOW_DRIVE, x_hub=0.58, r=TOW_R)
    box(p, rt.SPRING, -0.535, 0.535, TOW_DRIVE - 0.09, TOW_DRIVE + 0.09, 0.49, 0.60)
    for s in (-1, 1):
        rt.side_prism(p, rt.SPRING, [(TOW_DRIVE - 0.50, 0.59), (TOW_DRIVE + 0.50, 0.59), (TOW_DRIVE + 0.34, 0.49),
                                     (TOW_DRIVE - 0.34, 0.49)], s * 0.42, s * 0.52)
        rt.fuel_tank(p, s, -1.42, -0.42, x=0.80, z=0.52, radius=0.22, steps=False)
        box(p, rt.TANK, s * 0.98, s * 1.10, -1.30, -0.54, 0.42, 0.455)
        rt.mud_flap(p, s, 2.16, x0=0.60, x1=1.06, z0=0.24, z1=0.78)
    rc.mounts(p, (-1.55, -0.55), TOW_RAIL[1] - 0.002, TOW.floor - 0.078)
    _tow_tail(p)


def _tow_tail(p):
    """The last cross member's lamps and plate, between the rear lockers."""
    for s in (-1, 1):
        box(p, rt.DARK, s * 0.46, s * 0.63, 2.70, 2.745, 0.66, 0.99)
        for k in range(2):
            rt.lamp(p, rt.TAIL if k else rt.AMBER, "y", 2.766, 0.024, (s * (0.27 + 0.13 * k), 0.71), 0.055)
    rt.slab_face(p, rt.PLATE, fv.rect(-0.16, 0.16, 0.80, 0.94), lambda u, v: (u, 2.757, v), (0, 1, 0), (0, -0.012, 0),
                 [(rt.CABIN, fv.rect(-0.12, 0.12, 0.85, 0.89))])
    box(p, rt.DARK, -0.47, 0.47, 2.70, 2.746, 0.64, 0.80)


def _tow_body(p, c):
    """The wrecker body: deck, a locker each side ahead of and behind the wheel, an arch box over it and the top rail."""
    box(p, rt.STORE, -0.63, 0.63, -0.15, 2.75, 0.975, 1.06)
    for y in (0.0, 0.85, 2.30):
        box(p, rt.DARK, -0.47, 0.47, y - 0.04, y + 0.04, TOW_RAIL[1] - 0.002, 0.977)
    for n, s, y0, y1 in ((1, 1, -0.12, 0.95), (2, -1, -0.12, 0.95), (3, 1, 2.15, 2.77), (4, -1, 2.15, 2.77)):
        rc.locker(p, c.body, s, y0, y1, 0.52, 1.45, 0.62, 1.10, f"ToolDoor_{n}")
        fv.mark(p, CARGO, f"Cargo_{n}", (s * 0.86, (y0 + y1) / 2, 0.55), (0.40, y1 - y0 - 0.10, 0.75))
    for s in (-1, 1):
        box(p, c.body, s * 0.62, s * 1.10, 0.95 - 0.001, 2.15 + 0.001, 1.04, 1.45)
        rt.side_prism(p, rt.BLK, [(0.952, 1.05), (1.13, 1.0), (1.97, 1.0), (2.148, 1.05)], s * 0.62, s * 1.095)
        box(p, c.stripe, s * 0.615, s * 1.11, -0.135, 2.785, 1.449, 1.51)


def _boom_posts(p):
    """Two posts on the deck with the pins the boom turns on."""
    y, z = PIVOT_BOOM[1], PIVOT_BOOM[2]
    for s in (-1, 1):
        rt.side_prism(p, rt.DARK, [(y - 0.20, 1.058), (y + 0.34, 1.058), (y + 0.09, z + 0.09), (y - 0.09, z + 0.09)], s * 0.30, s * 0.40)
        rt.pin(p, (0.0, y, z), "x", s * 0.294, s * 0.302)
    box(p, rt.DARK, -0.30 - rt.EPS, 0.30 + rt.EPS, y + 0.10, y + 0.18, 1.059, 1.45)


def _boom(p):
    """The boom with its winch drum, cable, sheave head and the hollow sleeve the hook's cable runs in."""
    y, z = PIVOT_BOOM[1], PIVOT_BOOM[2]
    hang = TIP_Y + 0.10
    with p.part("Boom", pivot=PIVOT_BOOM, kind=rt.HINGE, axis="x", limit=25.0):
        rt.hinge(p, "x", PIVOT_BOOM, 0.07, 0.596, (), rt.DARK, (0, 0, -1))
        near = [(-0.12, y - 0.02, z - 0.085), (0.12, y - 0.02, z - 0.085), (0.12, y - 0.02, z + 0.085), (-0.12, y - 0.02, z + 0.085)]
        far = [(-0.08, TIP_Y, TIP_Z - 0.055), (0.08, TIP_Y, TIP_Z - 0.055), (0.08, TIP_Y, TIP_Z + 0.055), (-0.08, TIP_Y, TIP_Z + 0.055)]
        fv.hexa(p, BOOM, near, far)
        rt.side_prism(p, BOOM, [(y + 0.30, z - 0.01), (1.45, z - 0.17), (2.25, z + 0.25), (1.95, z + 0.21)], -0.055, 0.055)
        rt.turned(p, WINCH, "x", [(-0.19, 0.13), (0.19, 0.13)], (0.85, z + 0.22), n=10)
        for s in (-1, 1):
            rt.turned(p, rt.DARK, "x", sorted([(s * 0.188, 0.17), (s * 0.22, 0.17)]), (0.85, z + 0.22), n=10)
        pipe(p, CABLE, [(0.0, 0.85, z + 0.345), (0.0, TIP_Y, TIP_Z + 0.098)], 0.014, n=4)
        rt.turned(p, WINCH, "x", [(-0.095, 0.11), (0.095, 0.11)], (TIP_Y, TIP_Z), n=10)
        _sleeve(p, hang)


def _sleeve(p, y):
    """A square tube hanging from the sheave, open at both ends: the outer cable, the hook's own runs inside it."""
    def ring(half, z):
        return [V((-half, y - half, z)), V((half, y - half, z)), V((half, y + half, z)), V((-half, y + half, z))]

    kit.skin(p, [ring(0.024, 1.74), ring(0.024, TIP_Z), ring(0.012, TIP_Z), ring(0.012, 1.74)], CABLE, loop=True)


def _hook(p):
    """The block and hook on their cable, sliding down out of the boom's sleeve."""
    y = TIP_Y + 0.10
    with p.part("Hook", pivot=(0.0, y, 1.60), kind="slide", axis="z", limit=-0.40, on="Boom"):
        box(p, CABLE, -0.0123, 0.0123, y - 0.0123, y + 0.0123, 1.60, 2.20)
        rt.side_prism(p, HOOK, [(y - 0.05, 1.52), (y - 0.025, 1.47), (y + 0.025, 1.47), (y + 0.05, 1.52), (y + 0.035, 1.64),
                                     (y - 0.035, 1.64)], -0.055, 0.055)
        pipe(p, HOOK, [(0.0, y, 1.48), (0.0, y, 1.38), (0.0, y - 0.01, 1.32), (0.0, y + 0.04, 1.29), (0.0, y + 0.09, 1.33),
                              (0.0, y + 0.09, 1.40)], 0.022, n=4)


def _wheel_lift(p):
    """The towing arm under the tail with its cross bar and two L-shaped wheel cradles."""
    box(p, rt.DARK, -0.10, 0.10, 2.40, 2.56, 0.50, TOW_RAIL[0] + 0.002)
    box(p, rt.DARK, -0.47, 0.47, 2.44, 2.52, TOW_RAIL[0], 0.66)
    box(p, rt.DARK, -0.09, 0.09, 2.42, 3.13, 0.42, 0.52)
    box(p, rt.DARK, -0.895, 0.895, 3.08, 3.18, 0.40, 0.50)
    for s in (-1, 1):
        box(p, rt.DARK, s * 0.62, s * 0.90, 2.92, 3.25, 0.34, 0.42)
        box(p, rt.DARK, s * 0.84, s * 0.905, 2.92, 3.25, 0.42 - rt.EPS, 0.68)


def _light_bar(p, c):
    """A bar of amber lenses on two feet on the roof."""
    y = c.front + 0.55
    box(p, rt.BLK, -0.64, 0.64, y - 0.11, y + 0.11, c.top - 0.002, c.top + 0.03)
    for side, mid, colour, glow, strength, lenses in (("R", -0.375, rt.AMBER, "amber", 0.05, (0, 1)),
                                                      ("C", 0.0, LENS, "cool", 0.03, (2,)),
                                                      ("L", 0.375, rt.AMBER, "amber", 0.05, (3, 4))):
        with lamp.node(p, side, (mid, y, c.top + 0.028)):
            for k in lenses:
                x = -0.50 + 0.25 * k
                rt.front_prism(p, colour, [(x - 0.11, c.top + 0.028), (x + 0.11, c.top + 0.028), (x + 0.09, c.top + 0.11),
                                           (x - 0.09, c.top + 0.11)], y - 0.09, y + 0.09)
        lamp.marker(p, "Bar", side, (mid, y, c.top + 0.14), glow, 1.0, strength)


def _tow_cab(p, c):
    rc.front_wall(p, c)
    rc.screen(p, c)
    rc.floor_and_roof(p, c)
    rc.back_wall(p, c, half=0.55)
    for s, _ in rt.SIDES:
        rc.side(p, c, s)
        rc.door(p, c, s)
        rc.mirror(p, c, s, reach=0.22)
    _light_bar(p, c)
    rc.interior(p, c)


def tow_truck(name="RS_TowTruck_01"):
    """A medium-duty wrecker with a boom, hook, wheel lift and side lockers.

    Color sections (swatch: section name): paint_white: Cab and body; fabric_red: Stripe; barn_red: Boom; metal_galv: Bumper and
    grille; office_grey: Fuel tanks; siding_grey: Muffler; beard_grey: Rims and hubs; hair_grey: Mirrors and handles; concrete:
    Intake pipes; rock: Winch drum and sheave; tash_black: Hoist cable; fabric_mustard: Hook and block; grey_cat: Deck and
    lockers; metal_dark: Frame and wheel lift; black_c: Springs; black: Seals and trim; shadow: Vents and slots; rubber: Tires;
    rubber_b: Hoses and mud flaps; clear_glass: Windows; glass: Mirror glass; office_dark: Cab trim; fabric_grey: Seats;
    enamel_cream: Headliner and linings; screen: Instrument panels; black_b: Steering wheel; orange_cat: Marker lamps; porcelain:
    Light bar center; paint_yellow: Headlamps; label_red: Tail lamps; flannel: Gauge needles; label_white: License plates; paper:
    Gauge faces; egg_white: Filters; grey_suit: Engine block; fur_grey: Engine head; gold: Valve covers; rust: Exhaust manifold;
    wood_grey: Turbo and alternator; book_blue: Engine fan.
    """
    fv.FACTS[name] = {"tags": {}}
    p = rt._Truck(name)
    for s, side in rt.SIDES:
        rt.steer_wheel(p, f"Wheel_F{side}", s, TOW_STEER, r=TOW_R, x_in=0.81, width=0.26)
    rc.wheel_pairs(p, (TOW_DRIVE,), names="R", r=TOW_R, x_in=0.58, width=0.24)
    _tow_chassis(p)
    _tow_hood(p, TOW)
    _tow_cab(p, TOW)
    _tow_body(p, TOW)
    _boom_posts(p)
    _boom(p)
    _hook(p)
    _wheel_lift(p)
    return p


# ===== the fuel truck =============================================================================================================
FUEL = rc.Cab(x=1.15, front=-2.15, back=-0.68, floor=1.14, body="food_orange", stripe="paint_white", band=(1.52, 1.64), door_len=1.0,
              hip_x=0.52)
F_STEER, F_DRIVE = -2.90, (1.90, 3.05)
F_RAIL = (0.72, 0.98)
F_HOOD = (0.0, -3.645, 0.86)
F_NOSE1 = FUEL.front - 0.002
TANK_Y, TANK_Z, TANK_A, TANK_B = (-0.50, 3.62), 1.95, 1.14, 0.76
SHELL = "enamel_white"


def _arch(y):
    """The lower edge of the fuel truck's nose at y: it rises over the front wheel."""
    d = abs(y - F_STEER)
    return max(0.82, 0.52 + math.sqrt(0.62 ** 2 - d * d)) if d < 0.60 else 0.82


def _nose_section(y, w, top, fender):
    """The rounded nose cut across at y, fenders and hood in one shell open below."""
    low = _arch(y)
    half = [(1.19, low), (1.19, max(low + 0.05, fender - 0.09)), (1.14, max(low + 0.09, fender)), (w + 0.03, fender + 0.07),
            (w - 0.03, top - 0.17), (w - 0.16, top - 0.045), (0.34, top)]
    inner = [(0.34, top - 0.035), (w - 0.17, top - 0.08), (w - 0.065, top - 0.19), (w - 0.005, fender + 0.045),
             (1.11, max(low + 0.055, fender - 0.035)), (1.155, max(low + 0.025, fender - 0.11)), (1.155, low)]
    outer = [(-x, z) for x, z in half] + half[::-1]
    back = inner[::-1] + [(-x, z) for x, z in inner]
    return [V((x, y, z)) for x, z in outer + back]


NOSE_STATIONS = ((-3.66, 0.52, 1.58, 1.16), (-3.50, 0.62, 1.70, 1.23), (-3.28, 0.70, 1.76, 1.28), (-3.08, 0.74, 1.79, 1.30),
                 (-2.90, 0.77, 1.82, 1.31), (-2.72, 0.80, 1.85, 1.30), (-2.52, 0.86, 1.89, 1.28), (-2.30, 0.92, 1.93, 1.27),
                 (F_NOSE1, 0.95, 1.96, 1.26))


def _fuel_hood(p, c):
    """The long rounded nose with its fenders, oval grille and lamps, tipping forward."""
    with p.part("Hood", pivot=F_HOOD, kind=rt.HINGE, axis="x", limit=60.0):
        rt.hinge(p, "x", F_HOOD, 0.018, 0.92, (-0.38, 0.38), rt.DARK, (0, 0, -1))
        box(p, rt.DARK, -0.455, 0.455, -3.648, -3.622, 0.86, 0.90)
        rt.faceted(p, [_nose_section(*station) for station in NOSE_STATIONS], lambda i, k: c.body)
        half = [(1.17, 0.885), (1.17, 1.06), (1.12, 1.15), (0.55, 1.22), (0.49, 1.42), (0.37, 1.53), (0.33, 1.575)]
        nose = half + [(-x, z) for x, z in half[::-1]]
        rt.front_prism(p, c.body, nose, -3.665, -3.625)
        _fuel_face(p)
        for s in (-1, 1):
            pipe(p, rt.CHROME, [(s * 1.192, y, 1.02 if abs(y - F_STEER) > 0.62 else _arch(y) + 0.06) for y in
                                (-3.62, -3.40, -3.20, -3.05, -2.90, -2.75, -2.60, -2.40, -2.18)], 0.017)


def _fuel_face(p):
    """An oval grille with level bars and a round lamp in each fender's front."""
    def oval(rx, rz, z0):
        return [(rx * math.cos(math.tau * k / 14), z0 + rz * math.sin(math.tau * k / 14)) for k in range(14)]

    rt.slab_face(p, rt.CHROME, oval(0.44, 0.31, 1.17), lambda u, v: (u, -3.69, v), (0, -1, 0), (0, 0.028, 0),
                 [(None, oval(0.37, 0.25, 1.17))])
    rt.front_prism(p, rt.VOIDS, oval(0.385, 0.262, 1.17), -3.676, -3.663)
    for k in range(5):
        z = 1.00 + 0.085 * k
        wide = 0.38 * math.sqrt(1 - ((z + 0.015 - 1.17) / 0.26) ** 2)
        box(p, rt.CHROME, -wide, wide, -3.684, -3.67, z, z + 0.03)
    for s in (-1, 1):
        rt.turned(p, rt.CHROME, "y", [(-3.695, 0.125), (-3.66, 0.14)], (s * 0.82, 1.02), n=10)
        rt.lamp(p, rt.LAMP, "y", -3.722, -0.03, (s * 0.82, 1.02), 0.095, n=8)
        box(p, rt.AMBER, s * 0.99, s * 1.12, -3.676, -3.663, 0.99, 1.05)


def _fuel_engine(p):
    rt.radiator(p, -3.55, 0.82, 1.45, half=0.38, fan_z=1.14, fan_r=0.24)
    with fv.tag(p, "engine"):
        outlet = rt.inline_six(p, (0.0, -2.80, 0.62), (0.99, 0.90, 0.90))
    pipe(p, rt.DARK, [(0.0, -3.44, 1.14), (0.0, -3.38, 1.14)], 0.045)
    pipe(p, rt.RUBBER, [(0.22, -3.54, 1.42), (0.18, -3.34, 1.46), (0.06, -3.16, 1.30)], 0.045)
    rt.turned(p, rt.ENGINE, "y", [(-2.22, 0.17), (-1.35, 0.11)], (0.0, 0.89), n=8)
    pipe(p, rt.SPRING, [(0.0, -1.37, 0.89), (0.0, 0.40, 0.74), (0.0, F_DRIVE[0] - 0.10, 0.55)], 0.065)
    return outlet


def _fuel_chassis(p):
    rt.frame_rails(p, -3.57, 3.74, ((-3.52, 0.72, 0.80), (-0.55, 0.88, 0.96), (1.20, 0.88, 0.96), (3.70, 0.76, 0.96)), z=F_RAIL)
    for s in (-1, 1):
        box(p, rt.DARK, s * 0.41, s * 0.46, -3.69, -3.52, 0.74, 0.80)
    rt.plan_prism(p, rt.CHROME, [(-1.19, -3.72), (-1.06, -3.80), (1.06, -3.80), (1.19, -3.72), (1.19, -3.66), (-1.19, -3.66)],
                  0.48, 0.81)
    rt.slab_face(p, rt.PLATE, fv.rect(-0.17, 0.17, 0.56, 0.72), lambda u, v: (u, -3.807, v), (0, -1, 0), (0, 0.012, 0),
                 [(rt.CABIN, fv.rect(-0.12, 0.12, 0.62, 0.66))])
    rc.hinge_irons(p, F_HOOD, 0.76)
    rt.steer_axle(p, F_STEER, rail_z=F_RAIL[0])
    outlet = _fuel_engine(p)
    pipe(p, rt.DARK, [outlet, (0.48, -2.35, 0.95), (0.52, -2.05, 0.60), (-0.60, -1.60, 0.60), (-0.60, -0.80, 0.60)], 0.06)
    rt.turned(p, rt.STACK, "y", [(-1.45, 0.11), (-0.65, 0.11)], (-0.60, 0.60), n=8)
    box(p, rt.DARK, -0.62, -rt.RAIL_OUT + 0.002, -1.00, -0.94, 0.66, 0.76)
    rt.fuel_tank(p, 1, -1.92, -0.86, x=0.86, z=0.68, radius=0.26, steps=False)
    box(p, rt.TANK, 1.08, 1.19, -1.80, -0.98, 0.56, 0.595)
    box(p, rt.STORE, -1.08, -rt.RAIL_OUT + 0.002, -2.10, -1.55, 0.50, 0.94)
    for y in F_DRIVE:
        rt.drive_axle(p, y)
        box(p, rt.SPRING, -0.535, 0.535, y - 0.09, y + 0.09, 0.64, 0.74)
    for s in (-1, 1):
        box(p, rt.DARK, s * 0.43, s * 0.54, F_DRIVE[0] - 0.22, F_DRIVE[1] + 0.22, 0.56, 0.66)
    rc.mounts(p, (-1.95, -0.85), F_RAIL[1] - 0.002, FUEL.floor - 0.078)
    rc.rear_end(p, 3.74, z=0.76, flap_x=1.16, flap_top=0.94)


def _tank_ring(y, scale):
    return [V((TANK_A * scale * math.cos(math.tau * k / 24), y, TANK_Z + TANK_B * scale * math.sin(math.tau * k / 24)))
            for k in range(24)]


def _tank(p, c):
    """The oval tank with domed ends, a colored band along each side, two seams, saddles, lids and the walkway's rails."""
    y0, y1 = TANK_Y
    stations = ((y0, 0.78), (y0 + 0.04, 0.93), (y0 + 0.12, 1.0), (0.85, 1.0), (0.89, 1.0), (2.21, 1.0), (2.25, 1.0),
                (y1 - 0.12, 1.0), (y1 - 0.04, 0.93), (y1, 0.78))

    def shade(i, k):
        if i in (3, 5):
            return TANKWORK
        return c.body if k in (0, 11, 12, 23) and 1 < i < 7 else SHELL

    rt.faceted(p, [_tank_ring(y, s) for y, s in stations], shade)
    for y in (0.10, 1.35, 3.10):
        curve = [(x, TANK_Z - TANK_B * math.sqrt(1 - (x / TANK_A) ** 2) + 0.008) for x in (0.62, 0.34, 0.0, -0.34, -0.62)]
        rt.front_prism(p, rt.DARK, [(-0.62, F_RAIL[1] - 0.002), (0.62, F_RAIL[1] - 0.002)] + curve, y - 0.09, y + 0.09)
    for y in (0.35, 1.55, 2.75):
        rt.turned(p, TANKWORK, "z", [(TANK_Z + TANK_B - 0.02, 0.23), (TANK_Z + TANK_B + 0.07, 0.22)], (0.0, y), n=12)
        rt.turned(p, TANKWORK, "z", [(TANK_Z + TANK_B + 0.068, 0.09), (TANK_Z + TANK_B + 0.11, 0.07)], (0.0, y), n=8)
    top = TANK_Z + TANK_B * math.sqrt(1 - (0.55 / TANK_A) ** 2)
    for s in (-1, 1):
        pipe(p, WALK, [(s * 0.55, -0.10, top - 0.01), (s * 0.55, -0.02, 2.97), (s * 0.55, 3.22, 2.97), (s * 0.55, 3.30, top - 0.01)],
             0.022, n=4)
        for y in (0.95, 2.15):
            pipe(p, WALK, [(s * 0.55, y, top - 0.01), (s * 0.55, y, 2.97)], 0.018)


def _diamond(cu, cv, half):
    return [(cu, cv - half), (cu + half, cv), (cu, cv + half), (cu - half, cv)]


def _placard(p, place, facing, back, cu, cv):
    """A hazard diamond with the number 1203 in its surface."""
    marks = [(rt.PLATE, _diamond(cu, cv, 0.262)), ("cap_red", _diamond(cu, cv, 0.235))]
    marks += road_lib.block_marks(rt.PLATE, "cap_red", "1203", cu, cv - 0.045, 0.09)
    rt.slab_face(p, "cap_red", _diamond(cu, cv, 0.285), place, facing, back, marks)


def _ladder(p):
    """A ladder up the back of the tank."""
    y = TANK_Y[1] + 0.06
    for x in (0.45, 0.69):
        pipe(p, WALK, [(x, y, 1.06), (x, y, 2.98)], 0.022, n=4)
        for z in (1.55, 2.35):
            pipe(p, WALK, [(x, TANK_Y[1] - 0.005, z), (x, y, z)], 0.018)
    for k in range(7):
        box(p, WALK, 0.45, 0.69, y - 0.016, y + 0.016, 1.16 + 0.27 * k, 1.19 + 0.27 * k)


def _hose_bay(p):
    """The bay on the driver's side with its door, the hose reel and a nozzle."""
    rc.locker(p, FUEL.body, 1, -0.45, 0.65, 0.40, 1.16, 0.50, 1.19, "HoseDoor", latch=False)
    for y in (-0.30, 0.48):
        box(p, rt.DARK, rt.RAIL_OUT - 0.002, 0.502, y, y + 0.06, 0.76, 0.94)
    _placard_door(p)
    axle = (0.82, 0.02, 0.78)
    rt.pin(p, axle, "x", 0.528, 0.6703, half=0.014)          # the axle stub ends a hair inside the reel's flange
    with p.part("HoseReel", pivot=axle, kind=rt.SPIN, axis="x", limit=360.0):
        rt.turned(p, REEL, "x", [(0.67, 0.29), (0.70, 0.29)], axle[1:], n=12)
        rt.turned(p, rt.RUBBER, "x", [(0.695, 0.215), (0.985, 0.215)], axle[1:], n=12)
        rim = [(0.98, 0.245), (1.01, 0.245), (1.01, 0.29), (0.98, 0.29)]          # the open outer flange: a rim and four spokes
        lib.lathe(p, REEL, rim, centre=axle[1:], axis="x", n=12, wrap=True)
        box(p, REEL, 0.981, 1.009, axle[1] - 0.265, axle[1] + 0.265, axle[2] - 0.022, axle[2] + 0.022)
        box(p, REEL, 0.982, 1.008, axle[1] - 0.022, axle[1] + 0.022, axle[2] - 0.265, axle[2] + 0.265)
        rt.turned(p, REEL, "x", [(0.975, 0.07), (1.05, 0.06)], axle[1:], n=8)
        box(p, REEL, 1.045, 1.07, axle[1] - 0.02, axle[1] + 0.02, axle[2], axle[2] + 0.15)
    pipe(p, REEL, [(0.52, 0.50, 0.70), (0.90, 0.50, 0.70), (0.98, 0.50, 0.56)], 0.035)
    fv.mark(p, CARGO, "Cargo_1", (0.82, 0.45, 0.44), (0.45, 0.25, 0.30))


def _placard_door(p):
    """The door's placard rides the door, so it is added to that part."""
    with p.part("HoseDoor", pivot=(0.0, 0.0, 0.0)):
        _placard(p, lambda u, v: (1.198, u, v), (1, 0, 0), (-0.01, 0, 0), 0.10, 0.76)


def _valves(p):
    """The loading manifold on the passenger's side with three valve wheels, and the outlet pipe at the tail."""
    pipe(p, TANKWORK, [(0.0, 0.75, 1.22), (-0.30, 0.75, 1.08), (-0.82, 0.75, 0.80)], 0.065, n=6)
    pipe(p, TANKWORK, [(-0.82, 0.45, 0.80), (-0.82, 1.22, 0.80)], 0.075, n=6)
    for y in (0.52, 0.83, 1.14):
        rt.turned(p, TANKWORK, "x", [(-1.00, 0.055), (-0.80, 0.055)], (y, 0.80), n=8)
        rt.turned(p, rt.DARK, "x", [(-1.07, 0.018), (-0.99, 0.018)], (y, 0.80), n=6)
        fv.closed_ring(p, "book_red", V((-1.07, y, 0.80)), V((0, 1, 0)), V((0, 0, 1)), 0.095, 0.028, n=8)
        for across in ((0.095, 0.0), (0.0, 0.095)):
            pipe(p, "book_red", [(-1.07, y - across[0], 0.80 - across[1]), (-1.07, y + across[0], 0.80 + across[1])], 0.012)
    box(p, rt.DARK, -0.84, -rt.RAIL_OUT + 0.002, 0.96, 1.02, 0.80, 0.86)


def _fuel_cab(p, c):
    rc.front_wall(p, c)
    rc.screen(p, c)
    rc.floor_and_roof(p, c, crown=0.07)
    rc.back_wall(p, c, half=0.40)
    for s, _ in rt.SIDES:
        rc.side(p, c, s)
        rc.door(p, c, s)
        rc.mirror(p, c, s, reach=0.22)
    for x in (-0.80, -0.40, 0.0, 0.40, 0.80):
        rt.turned(p, rt.AMBER, "z", [(c.top - 0.004, 0.05), (c.top + 0.06, 0.04), (c.top + 0.085, 0.015)], (x, c.front + 0.19), n=6)
    rc.interior(p, c)


def fuel_truck(name="RS_FuelTruck_01"):
    """A rigid fuel delivery tanker with a rounded nose, an oval tank, a hose bay and valves.

    Color sections (swatch: section name): food_orange: Cab and tank band; paint_white: Cab stripe; enamel_white: Tank;
    metal_galv: Bumper and grille; office_grey: Fuel tank; siding_grey: Muffler; beard_grey: Rims and hubs; hair_grey: Mirrors and
    handles; rock: Rails and ladder; shingle: Lids and tank pipes; white_b: Hose reel; concrete: Intake pipes; grey_cat:
    Lockers; metal_dark: Frame and saddles; black_c: Springs; black: Window seals; shadow: Vents and slots; rubber: Tires;
    rubber_b: Hoses and mud flaps; cap_red: Hazard placards; book_red: Valve wheels; clear_glass: Windows; glass: Mirror glass;
    office_dark: Cab trim; fabric_grey: Seats; enamel_cream: Headliner and linings; screen: Instrument panels; black_b: Steering
    wheel; orange_cat: Marker lamps; paint_yellow: Headlamps; label_red: Tail lamps; flannel: Gauge needles; label_white: Plates
    and lettering; paper: Gauge faces; egg_white: Filters; grey_suit: Engine block; fur_grey: Engine head; gold: Valve covers;
    rust: Exhaust manifold; wood_grey: Turbo and alternator; book_blue: Engine fan.
    """
    fv.FACTS[name] = {"tags": {}}
    p = rt._Truck(name)
    for s, side in rt.SIDES:
        rt.steer_wheel(p, f"Wheel_F{side}", s, F_STEER)
    rc.wheel_pairs(p, F_DRIVE)
    _fuel_chassis(p)
    _fuel_hood(p, FUEL)
    _fuel_cab(p, FUEL)
    _tank(p, FUEL)
    _placard(p, lambda u, v: (-u, TANK_Y[1] + 0.012, v), (0, 1, 0), (0, -0.014, 0), 0.30, 1.80)
    _ladder(p)
    _hose_bay(p)
    _valves(p)
    return p


MODELS = {"RS_TowTruck_01": tow_truck, "RS_FuelTruck_01": fuel_truck}
COUPLED = {"RS_TowTruck_01": [("Boom", "Hook")]}


if __name__ == "__main__":
    lib.run(MODELS, "Roadside")
