"""The US ladder truck, tanker and brush truck. Run:  blender --python art/scripts/rescue_fire2.py  (builds rescue_staff.py's too).

Parts and sizes are in docs/assets/briefs/fire-ems.md. The ladder truck shares the pumper's cab and front axle."""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector as V

import fresh_build
import fresh_vehicles as fv
import props_lib
import rescue_parts as rp
import rescue_pumper as pm

RED, WHITE_STRIPE, INK = rp.US["fire_paint"]["red"]
FIRE = rp.US["words"]["fire"]


OUT = 0.9                       # m: how far each outrigger beam slides out


def outriggers(p, hw, ys):
    """Two pairs of beams that slide out sideways under the body, each with its jack and pad."""
    for y, end in zip(ys, ("F", "R")):
        fv.span(p, fv.DARK, -0.5, 0.5, y - 0.13, y + 0.13, 0.46, 0.665)          # the beams' housing on the frame
        for s, side in ((1, "L"), (-1, "R")):
            role, dy = f"Outrigger_{end}{side}", 0.065 * s
            with p.part(role, pivot=(s * 0.5, y + dy, 0.55), kind="slide", axis="x", limit=OUT * s):
                fv.span(p, fv.TRIM, -s * 0.48, s * (hw - 0.05), y + dy - 0.055, y + dy + 0.055, 0.49, 0.61)
                p.cyl(fv.DARK, (s * (hw - 0.12), y + dy, 0.5), 0.07, 0.32, n=8, axis="z")
            with p.part(f"Jack_{end}{side}", pivot=(s * (hw - 0.12), y + dy, 0.5), kind="slide", axis="z", limit=-0.3, on=role):
                p.cyl(fv.TRIM, (s * (hw - 0.12), y + dy, 0.5), 0.045, 0.3, n=8, axis="z")
                p.cyl(fv.TRIM, (s * (hw - 0.12), y + dy, 0.325), 0.16, 0.05, n=10, axis="z")


def ladder_section(p, y0, y1, half, z, depth):
    """A trussed section lying along y: two rails each side, posts, braces and rungs."""
    for s in (-1, 1):
        for za in (z, z + depth - 0.05):
            fv.span(p, fv.TRIM, s * (half - 0.05), s * half, y0, y1, za, za + 0.05)
        n = int((y1 - y0) / 0.8)
        for k in range(n + 1):
            y = y0 + (y1 - y0 - 0.03) * k / n
            fv.span(p, fv.TRIM, s * (half - 0.04), s * (half - 0.01), y, y + 0.03, z + 0.04, z + depth - 0.04)
            if k < n:
                fv._rod(p, fv.TRIM, (s * (half - 0.025), y, z + 0.04), (s * (half - 0.025), y + (y1 - y0) / n, z + depth - 0.04), 0.022)
    for k in range(int((y1 - y0) / 0.36)):
        y = y0 + 0.2 + k * 0.36
        fv.span(p, fv.TRIM, -half + 0.04, half - 0.04, y, y + 0.035, z + 0.008, z + 0.035)


BED_LIFT = 70.0                              # degrees the ladder's bed rises
RAM_FOOT, RAM_HEAD = (4.4, 2.75), (3.0, 2.75)          # (y, z): the lifting rams' pins with the ladder down, on the turntable and the bed
RAM_X = 0.46


def raised(point, pivot, degrees):
    """(y, z) `point` of the bed, the bed lifted `degrees` about its hinge: its forward end goes up."""
    a = math.radians(-degrees)
    u, v = point[0] - pivot[1], point[1] - pivot[2]
    return pivot[1] + u * math.cos(a) - v * math.sin(a), pivot[2] + u * math.sin(a) + v * math.cos(a)


def lift_rams(p, pivot):
    """The two rams under the ladder. Each cylinder turns on the turntable's pin and its rod slides out of it, so that both ends stay on
    their pins: `follow` has the viewer work both out from the bed's angle, and the limits are where they end up with the ladder full up."""
    head = raised(RAM_HEAD, pivot, BED_LIFT)
    dy, dz = head[0] - RAM_FOOT[0], head[1] - RAM_FOOT[1]
    rest = RAM_FOOT[0] - RAM_HEAD[0]
    swing = 180.0 - math.degrees(math.atan2(dz, dy))
    stretch = math.hypot(dy, dz) - rest
    for s, side in ((1, "L"), (-1, "R")):
        x, ram = s * RAM_X, f"Ram_{side}"
        follow = {"part": "LadderBed", "pin": [x, *RAM_HEAD]}          # its own side's pin: the viewer measures from the cylinder's pivot
        with p.part(ram, pivot=(x, *RAM_FOOT), kind=fv.HINGE, axis="x", limit=-round(swing, 2), on="Turntable", follow=follow):
            fv._rod(p, fv.DARK, (x, *RAM_FOOT), (x, RAM_FOOT[0] - 1.0, RAM_FOOT[1]), 0.08)
        with p.part(f"RamRod_{side}", pivot=(x, RAM_FOOT[0] - 0.3, RAM_FOOT[1]), kind="slide", axis="y", limit=-round(stretch, 3),
                    on=ram, follow=follow):
            fv._rod(p, fv.TRIM, (x, RAM_FOOT[0] - 0.3, RAM_FOOT[1]), (x, *RAM_HEAD), 0.045)


def turntable_and_ladder(p, y):
    """The turntable turns; the bed rides on it and lifts; two fly sections slide out of the bed toward the tip (forward)."""
    p.cyl(fv.DARK, (0, y, 2.33), 0.85, 0.18, n=16, axis="z")                       # fixed ring on the body
    fv.span(p, fv.DARK, -0.55, 0.55, y - 0.55, y + 0.55, 0.62, 2.25)               # the torque box down to the frame
    pivot = (0.0, y + 0.35, 3.2)
    with p.part("Turntable", pivot=(0.0, y, 2.42), kind="spin", axis="z", limit=360.0):
        p.cyl(fv.TRIM, (0, y, 2.47), 0.82, 0.14, n=16, axis="z")
        for s in (-1, 1):
            fv.prism(p, RED, [(y - 0.35, 2.53), (y + 0.65, 2.53), (y + 0.55, 3.28), (y + 0.15, 3.28)], s * 0.55, s * 0.64)
        fv.span(p, fv.BLK, 0.66, 1.0, y - 0.2, y + 0.3, 2.54, 2.6)                  # the operator's stand
        fv.span(p, fv.DARK, 0.66, 0.9, y - 0.25, y - 0.17, 2.6, 3.1)                # and control pedestal
        fv._rod(p, fv.DARK, (-0.55, pivot[1], pivot[2]), (0.55, pivot[1], pivot[2]), 0.12)
        fv._rod(p, fv.TRIM, (-0.57, *RAM_FOOT), (0.57, *RAM_FOOT), 0.045)             # the rams' foot pin
    with p.part("LadderBed", pivot=pivot, kind=fv.HINGE, axis="x", limit=-BED_LIFT, on="Turntable"):
        ladder_section(p, -3.9, y + 0.7, 0.54, 3.14, 0.42)
        for s in (-1, 1):                                                           # the lugs the lifting rams push on
            fv.span(p, fv.DARK, s * 0.50, s * 0.54, RAM_HEAD[0] - 0.1, RAM_HEAD[0] + 0.1, RAM_HEAD[1] - 0.09, 3.19)
            fv._rod(p, fv.TRIM, (s * 0.40, *RAM_HEAD), (s * 0.52, *RAM_HEAD), 0.045)
    lift_rams(p, pivot)
    with p.part("Fly_1", pivot=(0.0, y, 3.24), kind="slide", axis="y", limit=-7.0, on="LadderBed"):
        ladder_section(p, -4.15, y + 0.45, 0.46, 3.19, 0.34)
    with p.part("Fly_2", pivot=(0.0, y, 3.29), kind="slide", axis="y", limit=-7.0, on="Fly_1"):
        ladder_section(p, -4.4, y + 0.2, 0.38, 3.24, 0.26)
        fv.span(p, fv.DARK, -0.4, 0.4, -4.55, -4.38, 3.22, 3.3)                     # the tip's bar
    for s in (-1, 1):                                                               # the rest the ladder lies on, behind the cab
        fv.span(p, fv.DARK, s * 0.56, s * 0.66, -1.55, -1.4, 2.25, 3.139)
    fv.span(p, fv.DARK, -0.66, 0.66, -1.55, -1.4, 3.05, 3.139)


def ladder(name="GV_Fire_Ladder_01"):
    p = props_lib.Prop(name)
    hw, r, axles = pm.HW, pm.R, (2.9, 4.25)
    y0, y1 = -0.78, 5.65
    rp.wheels(p, [(pm.FRONT_Y, r, hw)] + [(y, r, hw) for y in axles], 0.34, dual=(1, 2))
    rp.frame_rails(p, pm.CAB_Y0 + 0.2, y1 - 0.1, 0.46, 0.64, half=0.46)
    for y in (-3.6, -2.4):
        fv.span(p, fv.DARK, -0.6, 0.6, y - 0.06, y + 0.06, 0.62, 0.67)
    fv.span(p, fv.DARK, -0.5, 0.5, -2.02, -0.75, 0.6, 1.1)
    pm.cab_shell(p)
    pm.cab_inside(p)
    pm.pump_panel(p)
    lockers = [(-0.68, 0.55, 0.78, 2.14), (0.65, 1.55, 0.78, 2.14), (2.35, 3.55, 1.36, 2.14), (3.7, 4.75, 1.36, 2.14)]
    number = 0
    for s, side in ((1, "L"), (-1, "R")):
        rp.skirt(p, s, hw, 2.25, y1, 0.66, 1.3, RED, [(y, r) for y in axles])
        for a, b in ((y0, 0.65 - 0.1), (0.55, 2.25)):
            rp.skirt(p, s, hw, a, b, 0.66, 0.78, RED)
        rp.wall(p, s, hw, y0, 2.25, 0.78, 2.25, RED, lockers[:2], pm.STRIPE)
        rp.wall(p, s, hw, 2.25, y1, 1.3, 2.25, RED, lockers[2:], pm.STRIPE)
        for k, (a, b, c, d) in enumerate(lockers, 1):
            number += 1
            rp.compartment(p, f"Locker_{side}{k}", s, hw, a, b, c, d, RED, f"Cargo_{number}", pm.STRIPE, depth=0.52)
        for y in axles:
            rp.arch_trim(p, s, hw, hw - 0.75, y, r, 0.66)
        fv.span(p, fv.TRIM, s * 0.55, s * (hw + 0.004), y0 - 0.005, y1, 2.248, 2.28)   # the deck
    fv.span(p, RED, -hw, hw, y0, y0 + 0.05, 0.9, 2.25)
    fv.span(p, RED, -hw, hw, y1 - 0.05, y1 - 0.001, 0.66, 2.25)
    outriggers(p, hw, (1.95, 5.2))
    turntable_and_ladder(p, 4.3)
    rp.tank(p, 1, hw - 0.3, -1.9, -0.9, 0.44, 0.19, frame_x=0.44)
    rp.rear_step(p, hw, y1, y1 - 0.15, 0.50, 0.661, deep=0.3)
    fv.driveline(p, -2.9, 2.4, axles[0], 0.46, r)
    fv.exhaust_run(p, (-0.3, -3.3, 0.7), 0.42, 1.4, -0.8)
    fv.span(p, fv.DARK, -hw + 0.12, hw - 0.12, -4.14, -3.9, pm.TOP + 0.155, pm.TOP + 0.21)
    for x, role in ((-0.92, "main"), (-0.46, "main"), (0.0, "front_centre"), (0.46, "main"), (0.92, "main")):
        rp.lamp_box(p, role, (x, -4.02, pm.TOP + 0.265), (0.3, 0.22, 0.11))
    for s in (-1, 1):
        rp.lamp_box(p, "main", (s * 0.95, pm.CAB_Y0 - 0.022, 1.73), (0.2, 0.04, 0.1))
        rp.lamp_box(p, "main", (s * (hw + 0.012), pm.CAB_Y0 + 0.07, 1.2), (0.04, 0.1, 0.16))
        rp.lamp_box(p, "main", (s * (hw - 0.17), y1 + 0.02, 2.05), (0.2, 0.045, 0.2), rear=True)
        rp.lamp_box(p, "main", (s * (hw - 0.17), y1 + 0.02, 0.95), (0.2, 0.045, 0.14), rear=True)
        rp.lamp_box(p, "main", (s * (hw + 0.012), y1 - 0.1, 1.0), (0.04, 0.08, 0.14))
    rp.lamp_box(p, "rear_centre", (0.0, y1 + 0.02, 2.05), (0.32, 0.045, 0.13), rear=True)
    pm.lettering(p)
    return p


def bonneted(p, hw, r, y_nose, y_cowl, y_back, rear_axles, floor=0.95, sides=12, rear_hw=None):
    """A conventional truck's front half in red: wheels, frame, nose, two-door cab and its steps. Returns the front axle's y."""
    front = y_cowl - (r + rp.ARCH_GAP) - 0.015
    rp.wheels(p, [(front, r, hw)] + [(y, r, rear_hw or hw) for y in rear_axles], 0.3, dual=tuple(range(1, 1 + len(rear_axles))), n=sides)
    z_front, z_cowl, belt, roof_z = floor + 0.62, floor + 0.73, floor + 0.78, floor + 1.45
    stripes = [(floor + 0.24, floor + 0.42, WHITE_STRIPE)]
    rp.nose(p, RED, hw, y_nose, y_cowl, z_front, z_cowl, floor - 0.12, front, r, floor - 0.2, stripes)
    rp.cab(p, RED, hw, y_cowl, y_back, floor, belt, roof_z, stripes)
    for s in (-1, 1):
        rp.step(p, s, hw, max(y_cowl + 0.06, front + r + 0.09), y_back - 0.05, floor - 0.36)
    for s in (-1, 1):
        rp.lamp_box(p, "main", (s * 0.33, y_nose - 0.05, floor + 0.2), (0.17, 0.035, 0.085))
        rp.lamp_box(p, "main", (s * (hw + 0.012), y_nose + 0.22, z_front - 0.1), (0.04, 0.17, 0.09))
    fv.span(p, fv.DARK, -0.6, 0.6, y_back - 0.5, y_back - 0.35, roof_z + 0.11, roof_z + 0.17)     # the light bar
    for x, role in ((-0.42, "main"), (0.0, "front_centre"), (0.42, "main")):
        rp.lamp_box(p, role, (x, y_back - 0.425, roof_z + 0.22), (0.32, 0.2, 0.1))
    return front


def floors(p, hw, spans, z=0.62):
    """The floor of a body, in the lengths between the wheel arches."""
    for a, b in spans:
        fv.span(p, fv.DARK, -hw + rp.WALL, hw - rp.WALL, a, b, z, z + 0.035)


def rear_lamps(p, hw, y, z):
    for s in (-1, 1):
        rp.lamp_box(p, "main", (s * (hw - 0.17), y + 0.02, z), (0.2, 0.045, 0.14), rear=True)
    rp.lamp_box(p, "rear_centre", (0.0, y + 0.02, z), (0.3, 0.045, 0.12), rear=True)


def oval(y, k, zc=1.78):
    """The tank's cross section at y, scaled by k: an oval with a flat upright facet on each side. The first and tenth edges are the facets."""
    side = [(1.17, -0.215), (1.17, 0.215)] + [(1.2 * math.cos(math.radians(t)), 0.62 * math.sin(math.radians(t)))
                                               for t in (36, 54, 72, 90, 108, 126, 144)]
    loop = side + [(-x, -z) for x, z in side]
    return [V((x * k, y, zc + z * k)) for x, z in loop]


def tank_shell(p, y0, y1):
    """The oval tank with drawn-in ends; FIRE is part of the two side facets."""
    rings = [oval(y0, 0.9), oval(y0 + 0.13, 1.0), oval(y1 - 0.13, 1.0), oval(y1, 0.9)]
    n = len(rings[0])
    for seg, (near, far) in enumerate(zip(rings, rings[1:])):
        axis = (0.0, (near[0].y + far[0].y) / 2, 1.78)
        for i in range(n):
            if not (seg == 1 and i in (0, n // 2)):
                p.poly(RED, [near[i], near[(i + 1) % n], far[(i + 1) % n], far[i]], away_from=axis)
    for ring, way in ((rings[0], -1), (rings[-1], 1)):
        p.poly(RED, ring, facing=(0, way, 0))
    a, b = y0 + 0.13, y1 - 0.13
    for s in (1, -1):
        rect = [(a, 1.565), (b, 1.565), (b, 1.995), (a, 1.995)]
        rp.lettered(p, RED, lambda y, z, s=s: (s * 1.17, y, z), (s, 0, 0), rect, 0.9, s, FIRE, 0.24, 1.66, INK)


def tanker(name="GV_Fire_Tanker_01"):
    p = props_lib.Prop(name)
    stripes = [(1.19, 1.37, WHITE_STRIPE)]
    hw, r, axles, y1 = 1.22, 0.52, (2.4, 3.75), 4.75
    front = bonneted(p, hw, r, -4.3, -2.85, -1.45, axles)
    rp.frame_rails(p, -4.2, y1 - 0.1, 0.5, 0.72)
    tank_shell(p, -1.25, 4.55)
    lockers = [(-0.95, 0.2, 0.72, 1.14), (0.35, 1.45, 0.72, 1.14)]          # low in the sides, between cab and rear wheels
    fv.span(p, RED, -hw + rp.WALL - 0.001, hw - rp.WALL + 0.001, -1.249, -1.21, 0.621, 1.397)     # the front bulkhead
    reach = r + rp.ARCH_GAP + 0.04
    floors(p, hw, ((-1.211, axles[0] - reach), (axles[1] + reach, y1 - 0.19)))
    for y in (-0.9, 0.6, 2.0, 3.3, 4.2):                                           # saddles from the frame into the tank
        fv.span(p, fv.DARK, -0.5, 0.5, y - 0.08, y + 0.08, 0.7, 1.3)
    p.cyl(fv.TRIM, (0, 0.2, 2.42), 0.3, 0.1, n=12, axis="z")                       # the fill hatch
    for s in (1, -1):
        rp.skirt(p, s, hw, -1.25, 1.55, 0.62, lockers[0][2], RED)
        rp.wall(p, s, hw, -1.25, 1.55, lockers[0][2], 1.19, RED, lockers)
        side = "L" if s > 0 else "R"
        for k, door in enumerate(lockers, 1):
            rp.compartment(p, f"Locker_{side}{k}", s, hw, *door, RED, f"Cargo_{k if s > 0 else k + 2}", depth=0.4)
        rp.skirt(p, s, hw, 1.55, y1 - 0.15, 0.62, 1.19, RED, [(y, r) for y in axles])
        rp.wall(p, s, hw, -1.25, y1 - 0.15, 1.19, 1.4, RED, (), stripes)
        for y in axles:
            rp.arch_trim(p, s, hw, hw - 0.7, y, r, 0.62)
        fv.span(p, fv.TRIM, s * 0.65, s * (hw + 0.004), -1.26, y1 - 0.15, 1.398, 1.44)      # walkway over the fenders
    for x, z in ((hw - 0.02, 1.53), ):                                              # hard suction hose on the walkway, under the word
        fv._barrel(p, fv.TYRE, (x, 1.5, z), 0.09, 4.6, "y", n=10)
        for y in (-0.75, 3.75):
            fv._barrel(p, rp.BRASS, (x, y, z), 0.105, 0.14, "y", n=10)
    p.cyl(fv.TRIM, (0, 4.66, 1.45), 0.19, 0.3, n=12, axis="y")                     # the dump valve
    fv.span(p, fv.DARK, -0.24, 0.24, 4.78, 4.84, 1.21, 1.69)
    p.cyl(rp.BRASS, (-0.55, 4.6, 1.5), 0.08, 0.16, n=10, axis="y")
    fv._rod(p, fv.TRIM, (0.75, 4.55, 1.1), (0.75, 4.55, 2.2), 0.04)
    rp.tank(p, 1, hw - 0.3, -1.35, -0.35, 0.45, 0.19, frame_x=0.44)
    rp.rear_step(p, hw, y1, y1 - 0.15, 0.55, 0.72)
    fv.span(p, fv.DARK, -hw + 0.02, hw - 0.02, y1 - 0.2, y1 + 0.001, 0.7, 1.19)
    rear_lamps(p, hw, y1, 0.92)
    fv.driveline(p, front + 0.5, axles[0] - 0.3, axles[0], 0.5, r)
    return p


def brush(name="GV_Fire_Brush_01"):
    p = props_lib.Prop(name)
    hw, r, rear, y1, floor = 1.05, 0.45, 1.65, 3.05, 0.85
    front = bonneted(p, hw, r, -3.2, -1.8, -0.55, (rear,), floor, sides=10, rear_hw=1.17)
    rp.frame_rails(p, -3.1, y1 - 0.05, 0.44, 0.62)
    stripes = [(floor + 0.24, floor + 0.42, WHITE_STRIPE)]
    lockers = [(-0.35, 0.75, 0.72, 1.3)]
    number = 0
    for s, side in ((1, "L"), (-1, "R")):
        rp.skirt(p, s, 1.17, 0.85, 2.3, 0.62, stripes[0][0], RED, [(rear, r)])
        rp.wall(p, s, 1.17, 0.85, 2.3, stripes[0][0], 1.38, RED, (), stripes)
        for a, b in ((-0.45, 0.85), (2.3, y1)):
            rp.skirt(p, s, 1.17, a, b, 0.62, 0.72, RED)
            rp.wall(p, s, 1.17, a, b, 0.72, 1.38, RED, [h for h in lockers if a < h[0] < b], stripes)
        for k, (a, b, c, d) in enumerate(lockers, 1):
            number += 1
            rp.compartment(p, f"Locker_{side}{k}", s, 1.17, a, b, c, d, RED, f"Cargo_{number}", stripes, depth=0.4)
        rp.arch_trim(p, s, 1.17, 0.5, rear, r, 0.62)
    fv.span(p, fv.TRIM, -1.18, 1.18, -0.46, y1, 1.378, 1.42)                        # the flat bed
    reach = r + rp.ARCH_GAP + 0.04
    floors(p, 1.17, ((-0.411, rear - reach), (rear + reach, y1 - 0.039)))
    for y in (-0.2, rear - 0.6, y1 - 0.3):
        fv.span(p, fv.DARK, -0.5, 0.5, y - 0.06, y + 0.06, 0.6, 1.38)
    for y in (-0.45, y1 - 0.04):
        fv.span(p, RED, -1.17, 1.17, y, y + 0.04, 0.62, 1.38)
    fv.span(p, "paint_white", -0.72, 0.72, 0.15, 1.95, 1.5, 2.12)                   # the water tank
    for y in (0.3, 1.8):
        fv.span(p, fv.DARK, -0.75, 0.75, y - 0.05, y + 0.05, 1.419, 1.53)
    p.cyl(fv.BLK, (0, 0.6, 2.13), 0.16, 0.05, n=10, axis="z")
    fv.span(p, fv.TRIM, -0.45, 0.45, 2.1, 2.5, 1.418, 1.78)                        # pump and its engine
    p.cyl(rp.BRASS, (0.47, 2.3, 1.6), 0.07, 0.08, n=10, axis="x")
    for s in (-1, 1):
        fv.span(p, fv.DARK, s * 0.36, s * 0.42, 2.7, 2.92, 1.419, 1.86)             # the reel's cheeks
    with p.part("HoseReel", pivot=(0, 2.81, 1.8), kind="spin", axis="x", limit=360.0):
        p.cyl(fv.TYRE, (0, 2.81, 1.8), 0.22, 0.6, n=8, axis="x")
        for x in (-0.33, 0.33):
            p.cyl(fv.TRIM, (x, 2.81, 1.8), 0.27, 0.04, n=8, axis="x")
    for s in (-1, 1):                                                                # the brush guard on the bumper
        fv.span(p, fv.BLK, s * 0.5, s * 0.58, -3.42, -3.36, floor - 0.18, floor + 0.55)
        fv.span(p, fv.BLK, s * 0.51, s * 0.57, -3.37, -3.3, floor - 0.1, floor - 0.04)
    for z in (floor + 0.25, floor + 0.5):
        fv.span(p, fv.BLK, -0.9, 0.9, -3.44, -3.4, z - 0.03, z + 0.03)
    fv.span(p, fv.TRIM, 0.4, hw - 0.14, -0.4, rear - r - 0.25, 0.3, 0.62)               # the fuel tank
    fv.span(p, fv.BLK, 0.42, 0.5, 0.0, 0.1, 0.55, 0.63)
    rp.rear_step(p, 1.17, y1, y1 - 0.15, 0.4, 0.56, deep=0.25, bars=3)
    fv.span(p, fv.DARK, -1.15, 1.15, y1 - 0.04, y1 + 0.001, 0.54, 0.64)
    rear_lamps(p, 1.17, y1, 1.0)
    fv.driveline(p, front + 0.5, rear - 0.3, rear, 0.42, r)
    return p


BUILDERS = {"GV_Fire_Ladder_01": ladder, "GV_Fire_Tanker_01": tanker, "GV_Fire_Brush_01": brush}


if __name__ == "__main__":
    import rescue_staff
    both = {**BUILDERS, **rescue_staff.BUILDERS}
    fresh_build.MODELS.update(both)
    for vehicle in both:
        _, built = fresh_build.build(vehicle)
        props_lib.common.export_fbx(built, f"Assets/Art/Global/Vehicles/Rescue/{vehicle}.fbx")
    props_lib.write_interactions()
