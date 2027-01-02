"""More that flies in a neon future: a police car, an ambulance, a cargo lifter and a delivery drone, near and far (docs/assets/briefs/boats.md, "In the air").

Run through tools/build_site_assets.py, group "fliers_neon". Own designs, from no film or game. The front faces -Y; they stand at the
origin's height on skids, the lifter on its container, and their lift pods tip forward to fly (`Pod_FL`...)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import era_neon as neon
import era_shapes as era
import fresh_lib as lib
from service_kit import light_bar, shield
from traffic_kit import BLACK, END, PILLAR, SCREEN, SIDES, STEEL, WHITE, WINDOW, block, pair, picture, picture_back, rod, strip
from traffic_neon import CYAN, GREEN_LIGHT, ORANGE, PANE, SHELL, VIOLET, bars, lift

PIECES, _piece = lib.registry()
#          y     low   w     waist w, z    deck w, z     middle
PATROL = [(-2.50, 0.52, 0.56, 0.72, 0.66, 0.56, 0.78, 0.80), (-2.05, 0.42, 0.74, 0.92, 0.70, 0.72, 0.88, 0.90), (-0.90, 0.38, 0.80, 1.00, 0.76, 0.82, 1.00, 1.02),
          (1.60, 0.38, 0.80, 1.02, 0.80, 0.84, 1.10, 1.12), (2.50, 0.52, 0.66, 0.84, 0.82, 0.70, 1.06, 1.07)]
PATROL_TOP = [(-1.40, 0.97, 0.74, 0.98, 0.70, 0.76, SCREEN), (-0.45, 1.46, 0.68, 1.58, 0.54, 0.78, WINDOW), (0.25, 1.48, 0.68, 1.61, 0.55, 0.79, PILLAR), (0.37, 1.48, 0.68, 1.61, 0.55, 0.79, WINDOW),
              (1.15, 1.47, 0.67, 1.59, 0.54, 0.78, SCREEN), (1.95, 1.09, 0.62, 1.10, 0.58, 0.66, END)]
RESCUE = [(-2.90, 0.70, 0.78, 0.96, 1.04, 0.80, 1.26, 1.28), (-2.55, 0.52, 0.90, 1.08, 1.06, 0.92, 1.36, 1.38), (2.70, 0.52, 0.90, 1.08, 1.06, 0.92, 1.40, 1.41), (2.92, 0.66, 0.80, 0.98, 1.06, 0.84, 1.34, 1.35)]
RESCUE_TOP = [(-2.50, 1.345, 0.84, 1.355, 0.80, 0.88, SCREEN), (-1.60, 2.20, 0.82, 2.34, 0.70, 0.90, WINDOW), (-0.80, 2.24, 0.84, 2.40, 0.72, 0.91, PILLAR), (2.62, 2.24, 0.84, 2.40, 0.72, 0.91, END)]
TRACTOR = [(-4.20, 1.70, 0.70, 0.88, 2.04, 0.72, 2.26, 2.28), (-3.85, 1.50, 0.86, 1.04, 2.06, 0.86, 2.36, 2.38), (-1.80, 1.50, 0.86, 1.04, 2.06, 0.86, 2.40, 2.41), (-1.55, 1.64, 0.76, 0.94, 2.06, 0.78, 2.34, 2.35)]
TRACTOR_TOP = [(-3.80, 2.345, 0.80, 2.355, 0.76, 0.84, SCREEN), (-3.10, 3.10, 0.78, 3.24, 0.66, 0.86, WINDOW), (-2.20, 3.12, 0.79, 3.27, 0.67, 0.86, PILLAR), (-1.70, 3.10, 0.78, 3.24, 0.66, 0.84, END)]


@pair(PIECES, "FlyingPolice", "GV_FlyingPolice")
def flying_police(p, far):
    """A flying police car: dark with white flanks and a badge, a bar of light in two colors, four pods."""
    neon.hull(p, far, PATROL, BLACK, CYAN)
    era.cabin(p, PATROL_TOP, 0.94, (BLACK, WHITE, PANE))
    lift(p, far, (("F", 1.50, -1.55, 0.72), ("R", 1.52, 1.62, 0.76)), (0.42, 0.22, 70.0))
    bars(p, (-2.51, 0.72, 0.80), (2.51, 0.94, 0.90))
    picture(p, BLACK, WHITE, strip(-0.95, 1.10, 0.40, 0.745))
    picture(p, WHITE, VIOLET, shield(-0.10, 0.575, 0.10))
    light_bar(p, (CYAN, VIOLET), 0.15, 1.60, 0.52)
    for s in SIDES:
        neon.skin_plate(p, BLACK, s * 0.66, 0.06, [(1.70, 1.05), (2.42, 1.00), (2.66, 1.52), (2.36, 1.52)], lean=s * 0.12)
    neon.skids(p, far, 0.70, -1.25, 1.25, 0.42)
    if far:
        return p
    era.screen_frame(p, BLACK, (-1.40, 0.71, 0.975), (-0.45, 0.55, 1.565), 0.018)
    return p


@pair(PIECES, "FlyingAmbulance", "GV_FlyingAmbulance")
def flying_ambulance(p, far):
    """A flying ambulance: a tall white body, a green plus and an orange stripe, doors at the back, four large pods."""
    neon.hull(p, far, RESCUE, WHITE, GREEN_LIGHT)
    era.cabin(p, RESCUE_TOP, 1.33, (WHITE, WHITE, PANE))
    lift(p, far, (("F", 1.58, -1.80, 0.90), ("R", 1.58, 1.84, 0.90)), (0.48, 0.24, 70.0))
    bars(p, (-2.91, 1.16, 1.36), (2.93, 1.20, 1.36))
    picture(p, WHITE, ORANGE, strip(-2.30, 2.50, 0.74, 0.90))
    picture(p, WHITE, "glow_green", strip(0.54, 1.26, 1.69, 1.91))               # a plus: a bar, then what stands out above and below it
    picture(p, WHITE, "glow_green", strip(0.79, 1.01, 1.46, 2.14))
    light_bar(p, (CYAN, CYAN), -1.10, 2.37, 0.60)
    neon.skids(p, far, 0.78, -1.70, 1.70, 0.56)
    if far:
        return p
    picture_back(p, WHITE, SHELL, strip(-0.015, 0.015, 1.45, 2.20))             # the two rear doors
    era.screen_frame(p, WHITE, (-2.50, 0.81, 1.35), (-1.60, 0.71, 2.32), 0.020)
    return p


@pair(PIECES, "FlyingLifter", "GV_FlyingLifter")
def flying_lifter(p, far):
    """A cargo lifter: a small cab, a long spine with six pods, and a container held under it by claws."""
    neon.hull(p, far, TRACTOR, ORANGE, CYAN)
    era.cabin(p, TRACTOR_TOP, 2.33, (ORANGE, ORANGE, PANE))
    block(p, SHELL, (-0.55, -1.70, 2.70), (0.55, 4.60, 3.20), cut=0.0 if far else 0.08)
    block(p, SHELL, (-0.50, -1.75, 1.90), (0.50, -1.45, 2.90))
    block(p, "trailer_teal", (-1.20, -1.30, 0.0), (1.20, 4.40, 2.50))
    lift(p, far, (("F", 2.05, -2.90, 2.00),), (0.58, 0.26, 70.0))
    lift(p, far, (("M", 1.95, 0.20, 2.95), ("R", 1.95, 3.90, 2.95)), (0.72, 0.30, 70.0))
    for s in SIDES:
        for y in (0.20, 3.90):
            rod(p, STEEL, (s * 0.50, y, 2.95), (s * 1.10, y, 2.95), 0.10, n=4 if far else 6)
        rod(p, STEEL, (s * 0.80, -2.90, 2.00), (s * 1.20, -2.90, 2.00), 0.08, n=4)
        for y in (-0.60, 2.20):                                                 # claws
            block(p, STEEL, (*sorted((s * 0.50, s * 1.28))[:1], y, 2.48), (sorted((s * 0.50, s * 1.28))[1], y + 0.30, 2.74))
            block(p, STEEL, (*sorted((s * 1.18, s * 1.28))[:1], y, 1.90), (sorted((s * 1.18, s * 1.28))[1], y + 0.30, 2.60))
    bars(p, (-4.21, 2.12, 1.24), (4.61, 3.02, 0.80))
    if far:
        return p
    era.screen_frame(p, ORANGE, (-3.80, 0.77, 2.35), (-3.10, 0.67, 3.22), 0.020)
    for k in range(6):                                                          # the ribs of the container
        picture(p, "trailer_teal", "siding_grey", strip(-0.95 + 0.90 * k, -0.85 + 0.90 * k, 0.20, 1.80))
    picture_back(p, "trailer_teal", "siding_grey", strip(-0.03, 0.03, 0.15, 2.35))
    return p


@pair(PIECES, "DeliveryDrone", "GV_DeliveryDrone")
def delivery_drone(p, far):
    """A delivery drone without a crew: a flat body with one lit eye, four pods on arms, a parcel in its grip."""
    lib.skin(p, WHITE, [[(w, y, z0), (w, y, z1), (-w, y, z1), (-w, y, z0)] for y, w, z0, z1 in ((-0.95, 0.30, 1.00, 1.14), (-0.60, 0.46, 0.92, 1.26), (0.60, 0.46, 0.92, 1.28), (0.95, 0.32, 1.00, 1.18))])
    block(p, "crust", (-0.42, -0.50, 0.10), (0.42, 0.50, 0.94))
    for role, y in (("F", -0.95), ("R", 0.95)):
        for s in SIDES:
            at = (s * 1.05, y, 1.12)
            (neon.far_pod(p, at, 0.42, 0.16) if far else neon.pod(p, f"Pod_{role}{era.letter(s)}", at, 0.42, 0.16, 60.0))
            rod(p, STEEL, (s * 0.38, y * 0.55, 1.10), (s * 0.66, y, 1.12), 0.045, n=4)
    for s in SIDES:
        x = sorted((s * 0.40, s * 0.48))
        block(p, STEEL, (x[0], -0.20, 0.34), (x[1], 0.20, 0.96))
        lib.sweep(p, STEEL, [(s * 0.40, -0.55, 0.95), (s * 0.62, -0.60, 0.0213), (s * 0.62, 0.60, 0.0213), (s * 0.40, 0.55, 0.95)], 0.03, n=3)
    block(p, "glow_warm", (-0.14, -0.985, 1.02), (0.14, -0.93, 1.12))
    block(p, "glow_red", (-0.20, 0.93, 1.06), (0.20, 0.985, 1.11))
    if far:
        return p
    picture(p, "crust", "wood_light", strip(-0.08, 0.08, 0.10, 0.84))
    block(p, CYAN, (-0.20, -0.30, 1.24), (0.20, 0.30, 1.285))
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Vehicles/Air")
