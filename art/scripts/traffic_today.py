"""More of today's traffic: a hatchback, a city car, a station wagon, a coupe, an SUV, a minivan, a four-door pickup, a parcel van and a garbage
truck, near and far (docs/assets/briefs/street-traffic.md).

Run through tools/build_site_assets.py, group "traffic_today". Own designs, no maker's. The front faces -Y.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
from traffic_kit import (AMBER, BLACK, CHROME, END, PILLAR, SCREEN, SIDES, STEEL, WHITE, WINDOW, Plan, block, cabin_wall, frame_rails, pair, picture, rod, strip, vehicle)

PIECES, _piece = lib.registry()
SLATE, YELLOW, GREEN, RED, BLUE, TAN, SILVER = "fabric_blue", "banana_yellow", "tractor_green", "label_red", "truck_blue", "stucco", "siding_grey"
PLASTIC = "office_dark"


@pair(PIECES, "Hatchback", "GV_Hatchback")
def hatchback(p, far):
    """A compact five-door: short nose, upright tail."""
    plan = Plan(1.84, 0.20, 0.72, [(-2.20, 0.80, 0.68, 0.10), (-2.02, 0.93, 0.78, 0.02), (-1.00, 1.0, 0.95, 0), (1.70, 1.0, 0.99, 0), (2.08, 0.95, 0.98, 0.03), (2.20, 0.87, 0.91, 0.10)],
                [(-1.14, 0.985, SCREEN), (-0.36, 1.41, WINDOW), (0.24, 1.48, PILLAR), (0.33, 1.48, WINDOW), (1.24, 1.45, PILLAR), (1.68, 1.39, SCREEN), (2.07, 1.01, END)], 0.93,
                (-1.36, 1.40), 0.325, RED, doors=(-0.90, 0.28, 1.16), handles=((0.12, 0.86), (1.02, 0.87)), front=((0.58, 0.62, 0.26, 0.11),), rear=((0.64, 0.80, 0.22, 0.17),),
                grille=(0.46, 0.96, 0.14, BLACK), bumper=(0.34, 0.40, 0.12, PLASTIC), mirror=(-0.72, 0.96), plates=(0.35, 0.60))
    vehicle(p, far, plan)
    block(p, RED, (-0.50, 1.62, 1.385), (0.50, 1.86, 1.42))
    return p


@pair(PIECES, "CityCar", "GV_CityCar")
def city_car(p, far):
    """A tiny three-door town car, tall for its length, with a white roof."""
    plan = Plan(1.66, 0.20, 0.67, [(-1.80, 0.80, 0.70, 0.10), (-1.63, 0.94, 0.82, 0.02), (-0.95, 1.0, 0.97, 0), (1.45, 1.0, 1.00, 0), (1.70, 0.95, 0.99, 0.03), (1.80, 0.88, 0.93, 0.10)],
                [(-1.16, 0.985, SCREEN), (-0.50, 1.43, WINDOW), (-0.05, 1.50, WINDOW), (0.50, 1.51, PILLAR), (0.62, 1.50, WINDOW), (1.16, 1.48, PILLAR), (1.32, 1.46, SCREEN),
                 (1.70, 1.03, END)], 0.94, (-1.14, 1.16), 0.29, YELLOW, WHITE, doors=(-0.72, 0.52), handles=((0.36, 0.88),), front=((0.52, 0.66, 0.20, 0.20),),
                rear=((0.60, 0.80, 0.15, 0.20),), grille=(0.47, 0.70, 0.10, BLACK), bumper=(0.35, 0.40, 0.12, PLASTIC), mirror=(-0.74, 0.97), plates=(0.36, 0.62), tyre=0.18)
    return vehicle(p, far, plan)


@pair(PIECES, "Estate", "GV_StationWagon")
def station_wagon(p, far):
    """A long low wagon with rails on its roof."""
    plan = Plan(1.86, 0.19, 0.74, [(-2.42, 0.80, 0.68, 0.10), (-2.22, 0.94, 0.78, 0.02), (-1.10, 1.0, 0.95, 0), (2.00, 1.0, 0.99, 0), (2.30, 0.96, 0.98, 0.03), (2.42, 0.88, 0.91, 0.10)],
                [(-1.20, 0.985, SCREEN), (-0.38, 1.40, WINDOW), (0.20, 1.46, PILLAR), (0.29, 1.46, WINDOW), (1.14, 1.45, PILLAR), (1.24, 1.45, WINDOW), (1.84, 1.42, PILLAR), (1.94, 1.40, SCREEN),
                 (2.30, 1.01, END)], 0.93, (-1.46, 1.38), 0.335, SLATE, doors=(-0.92, 0.25, 1.15), handles=((0.09, 0.86), (1.00, 0.87)), front=((0.60, 0.63, 0.28, 0.10),),
                rear=((0.66, 0.82, 0.20, 0.18),), grille=(0.47, 0.86, 0.17, BLACK), bumper=(0.33, 0.38, 0.11, PLASTIC), mirror=(-0.74, 0.96), plates=(0.34, 0.62))
    vehicle(p, far, plan)
    for s in SIDES:
        rod(p, BLACK, (s * 0.60, -0.10, 1.47), (s * 0.60, 1.75, 1.45), 0.025, n=3 if far else 5)
    return p


@pair(PIECES, "Coupe", "GV_Coupe")
def coupe(p, far):
    """A low two-door: long hood, a roof that runs down to the tail, a lip on its end."""
    plan = Plan(1.88, 0.16, 0.74, [(-2.27, 0.78, 0.62, 0.08), (-2.05, 0.94, 0.76, 0), (-1.84, 0.98, 0.86, 0), (-0.90, 1.0, 0.92, 0), (1.50, 1.0, 0.95, 0), (2.10, 0.96, 0.96, 0.04),
                                     (2.27, 0.87, 0.90, 0.14)],
                [(-0.98, 0.955, SCREEN), (-0.06, 1.27, WINDOW), (0.34, 1.32, WINDOW), (0.82, 1.30, PILLAR), (1.02, 1.27, SCREEN), (1.94, 0.985, END)], 0.90,
                (-1.38, 1.35), 0.335, SILVER, doors=(-0.74, 0.62), handles=((0.46, 0.82),), front=((0.60, 0.58, 0.28, 0.07),), rear=((0.52, 0.80, 0.50, 0.08),),
                grille=(0.38, 1.00, 0.18, PLASTIC), bumper=(0.24, 0.34, 0.10, PLASTIC), mirror=(-0.56, 0.92), plates=(0.34, 0.60), tyre=0.23, lean=0.32)
    vehicle(p, far, plan)
    block(p, BLACK, (-0.72, 2.02, 0.94), (0.72, 2.22, 1.01))
    return p


@pair(PIECES, "Suv", "GV_SUV")
def suv(p, far):
    """A big square SUV: three rows of windows, rails on the roof, steps along its sides."""
    plan = Plan(1.98, 0.30, 0.86, [(-2.50, 0.86, 0.94, 0.12), (-2.34, 0.96, 1.05, 0.04), (-1.10, 1.0, 1.13, 0), (2.38, 1.0, 1.15, 0), (2.50, 0.94, 1.10, 0.10)],
                [(-1.24, 1.17, SCREEN), (-0.68, 1.71, WINDOW), (-0.10, 1.78, PILLAR), (0.00, 1.78, WINDOW), (0.92, 1.78, PILLAR), (1.02, 1.78, WINDOW), (1.92, 1.77, PILLAR), (2.12, 1.75, SCREEN),
                 (2.41, 1.18, END)], 1.10, (-1.52, 1.50), 0.39, "office_grey", doors=(-0.94, -0.05, 0.96), handles=((-0.20, 1.02), (0.80, 1.02)), front=((0.66, 0.84, 0.28, 0.16),),
                rear=((0.80, 0.98, 0.14, 0.34),), grille=(0.78, 0.96, 0.26, CHROME), bumper=(0.50, 0.54, 0.16, PLASTIC), mirror=(-0.86, 1.14), plates=(0.50, 0.76), tyre=0.24, lean=0.14)
    vehicle(p, far, plan)
    for s in SIDES:
        rod(p, BLACK, (s * 0.72, -0.20, 1.775), (s * 0.72, 1.95, 1.77), 0.028, n=3 if far else 5)
        if not far:
            block(p, PLASTIC, (s * 0.90 - 0.09, -0.92, 0.27), (s * 0.90 + 0.09, 0.92, 0.33))
    return p


@pair(PIECES, "Minivan", "GV_Minivan")
def minivan(p, far):
    """A family van: the screen carries on the line of a short hood, a rail for the sliding door."""
    plan = Plan(1.98, 0.20, 0.78, [(-2.57, 0.80, 0.72, 0.10), (-2.36, 0.94, 0.85, 0.02), (-1.50, 1.0, 1.02, 0), (2.38, 1.0, 1.05, 0), (2.57, 0.93, 0.99, 0.10)],
                [(-1.72, 1.03, SCREEN), (-0.72, 1.63, WINDOW), (-0.08, 1.74, PILLAR), (0.02, 1.74, WINDOW), (1.10, 1.74, PILLAR), (1.20, 1.74, WINDOW), (2.10, 1.71, PILLAR), (2.24, 1.69, SCREEN),
                 (2.50, 1.07, END)], 0.99, (-1.62, 1.44), 0.35, TAN, doors=(-1.12, -0.03, 1.12), handles=((-0.18, 0.92), (0.12, 0.92)), front=((0.62, 0.68, 0.30, 0.12),),
                rear=((0.80, 1.00, 0.12, 0.34),), grille=(0.50, 1.00, 0.16, BLACK), bumper=(0.34, 0.42, 0.12, PLASTIC), mirror=(-1.06, 1.03), plates=(0.35, 0.70), lean=0.16)
    vehicle(p, far, plan)
    if not far:
        for s in SIDES:
            block(p, BLACK, (s * 0.988 - 0.012, 1.18, 0.875), (s * 0.988 + 0.012, 2.25, 0.895))
    return p


@pair(PIECES, "CrewPickup", "GV_CrewPickup")
def crew_pickup(p, far):
    """A full-size pickup with four doors and a short bed."""
    plan = Plan(2.06, 0.38, 0.90, [(-2.94, 0.88, 1.06, 0.14), (-2.76, 0.96, 1.16, 0.04), (-1.60, 1.0, 1.22, 0), (1.02, 1.0, 1.22, 0), (1.03, 1.0, 1.22, 0, 0.93), (2.84, 1.0, 1.24, 0, 0.93),
                                     (2.85, 1.0, 1.24, 0), (2.94, 0.98, 1.22, 0.10)],
                [(-1.46, 1.255, SCREEN), (-0.78, 1.83, WINDOW), (-0.22, 1.92, PILLAR), (-0.12, 1.92, WINDOW), (0.60, 1.91, PILLAR), (0.72, 1.89, SCREEN), (0.94, 1.27, END)], 1.19,
                (-1.95, 1.79), 0.40, BLUE, doors=(-1.10, -0.17, 0.72), handles=((-0.32, 1.10), (0.56, 1.10)), front=((0.74, 0.94, 0.28, 0.20),), rear=((0.90, 1.00, 0.12, 0.32),),
                grille=(0.90, 1.04, 0.34, CHROME), bumper=(0.58, 0.60, 0.18, CHROME), mirror=(-1.02, 1.24), plates=(0.60, 0.80), tyre=0.26, lean=0.15)
    vehicle(p, far, plan)
    if not far:
        p.box(BLACK, (0, 2.945, 1.12), (0.30, 0.04, 0.06))
    return p


@pair(PIECES, "ParcelVan", "GV_ParcelVan")
def parcel_van(p, far):
    """A walk-in delivery van: a tall box on a truck's frame, its driver behind an upright screen."""
    plan = Plan(2.26, 0.42, 0.94, [(-3.60, 0.86, 1.08, 0.14), (-3.42, 0.96, 1.18, 0.04), (-2.80, 1.0, 1.28, 0), (3.52, 1.0, 1.28, 0), (3.60, 0.98, 1.26, 0.08)],
                [(-3.02, 1.31, SCREEN), (-2.62, 2.66, WINDOW), (-1.80, 2.88, PILLAR), (3.46, 2.88, PILLAR), (3.53, 2.86, END)], 1.24, (-2.44, 1.95), 0.41, WHITE, lower=BLUE,
                doors=(-1.82,), handles=((-1.98, 1.14),), front=((0.78, 0.98, 0.24, 0.18),), rear=((0.96, 1.02, 0.14, 0.28),), grille=(0.92, 0.94, 0.28, BLACK),
                bumper=(0.58, 0.58, 0.18, PLASTIC), mirror=(-2.66, 1.60), plates=(0.58, 0.84), tyre=0.26, lean=0.05, cab_in=0.06)
    vehicle(p, far, plan)
    picture(p, BLUE, cabin_wall(plan), strip(-1.60, 3.20, 1.92, 2.10))
    p.box(SILVER, (0, 3.53, 1.95), (1.56, 0.06, 1.50))                          # the roll-up door
    if far:
        return p
    for z in (1.45, 1.75, 2.05, 2.35):
        p.box(STEEL, (0, 3.56, z), (1.52, 0.02, 0.02))
    for x in (-0.5, 0.0, 0.5):
        p.box(AMBER, (x, -1.80, 2.885), (0.12, 0.10, 0.05))
    return p


@pair(PIECES, "GarbageTruck", "GV_GarbageTruck")
def garbage_truck(p, far):
    """A rear loader: a flat-nosed cab, a ribbed body, the open hopper at the back with a step on each side."""
    plan = Plan(2.44, 0.50, 1.12, [(-4.30, 0.92, 1.52, 0.10), (-4.18, 1.0, 1.58, 0.02), (-2.60, 1.0, 1.58, 0), (-2.50, 0.98, 1.56, 0)],
                [(-4.24, 1.62, SCREEN), (-4.06, 2.56, WINDOW), (-3.10, 2.70, PILLAR), (-2.54, 2.68, END)], 1.53, (-3.42, 1.85), 0.50, WHITE, rear_roof=1.02,
                doors=(-4.02, -2.84), handles=((-2.98, 1.42),), front=((0.88, 0.90, 0.28, 0.18),), rear=((1.02, 1.32, 0.16, 0.22),), tail=4.20,
                grille=(1.22, 1.30, 0.34, BLACK), bumper=(0.66, 0.0, 0.24, STEEL), mirror=(-4.10, 1.95), plates=(0.66, 1.05), tyre=0.30, lean=0.05, cab_in=0.06)
    vehicle(p, far, plan)
    frame_rails(p, -2.70, 3.70, 1.10)
    side = [(-2.25, 1.06), (-2.25, 3.10), (2.30, 3.30), (3.05, 3.22), (4.15, 2.30), (4.15, 1.90), (3.30, 1.75), (3.30, 1.06)]
    lib.prism(p, GREEN, side, -1.16, 1.16, plane="x")
    for s in SIDES:                                                             # the sides of the hopper, open between them
        x = sorted((s * 1.16, s * 1.04))
        lib.prism(p, GREEN, [(3.28, 1.06), (3.28, 1.78), (4.17, 1.93), (4.20, 1.06), (3.90, 0.80)], x[0], x[1], plane="x")
    block(p, STEEL, (-1.05, 3.20, 0.86), (1.05, 4.205, 1.12))
    block(p, BLACK, (-1.06, 3.28, 1.10), (1.06, 3.34, 1.77))
    if far:
        return p
    for y in (-1.70, -0.85, 0.0, 0.85, 1.70):
        for s in SIDES:
            p.box(GREEN, (s * 1.17, y, 2.12), (0.09, 0.10, 2.02))
    for s in SIDES:
        rod(p, CHROME, (s * 1.20, 3.50, 2.30), (s * 1.20, 2.40, 3.00), 0.05, n=6)
        block(p, STEEL, (s * 0.90 - 0.28, 4.00, 0.46), (s * 0.90 + 0.28, 4.34, 0.51))                       # a step to ride on, and a rail to hold
        for x in (0.68, 1.12):
            block(p, STEEL, (s * x - 0.025, 4.06, 0.48), (s * x + 0.025, 4.14, 0.92))
        rod(p, CHROME, (s * 1.20, 4.10, 1.20), (s * 1.20, 4.10, 2.10), 0.022, n=5)
        for z in (1.26, 2.04):
            rod(p, CHROME, (s * 1.12, 4.10, z), (s * 1.20, 4.10, z), 0.018, n=4)
        p.box(AMBER, (s * 0.60, -2.90, 2.71), (0.24, 0.16, 0.10))
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Vehicles/Traffic")
