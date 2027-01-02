"""One more vehicle of today's city streets: a stretched limousine for Las Vegas, near and far (docs/assets/briefs/city-traffic.md).

Run through tools/build_site_assets.py, group "cities_today". Own design, no maker's. The front faces -Y.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
from traffic_kit import BLACK, CHROME, END, PILLAR, SCREEN, SIDES, WINDOW, Plan, block, pair, panes, vehicle

PIECES, _piece = lib.registry()
BODY = "paint_white"                     # not the white of its number plates


@pair(PIECES, "Limousine", "GV_Limousine")
def limousine(p, far):
    """A white sedan cut in two with three meters put between: a long row of windows under one flat roof."""
    plan = Plan(1.98, 0.22, 0.74, [(-4.20, 0.84, 0.74, 0.12), (-4.00, 0.96, 0.90, 0.02), (-2.66, 1.0, 1.00, 0), (3.10, 1.0, 1.02, 0), (4.02, 0.97, 1.00, 0.04), (4.20, 0.88, 0.92, 0.14)],
                [(-2.74, 1.02, SCREEN), (-2.06, 1.42, WINDOW), (-1.42, 1.48, PILLAR), *panes(-1.28, 2.42, 2 if far else 4, 1.49), (2.44, 1.47, PILLAR), (2.58, 1.45, SCREEN), (3.24, 1.02, END)], 0.97,
                (-3.26, 2.96), 0.35, BODY, doors=(-2.20, -1.35, 1.56, 2.46), handles=((-1.52, 0.90), (1.70, 0.90)), front=((0.68, 0.68, 0.34, 0.15),), rear=((0.72, 0.80, 0.34, 0.15),),
                grille=(0.68, 0.72, 0.17, CHROME), bumper=(0.42, 0.44, 0.17, CHROME), mirror=(-2.10, 1.02), plates=(0.44, 0.62), tyre=0.22, lean=0.18, cab_in=0.10)
    vehicle(p, far, plan)
    if not far:
        for s in SIDES:
            block(p, CHROME, (s * 0.975 - 0.02, -2.56, 0.64), (s * 0.975 + 0.02, 2.30, 0.67))
        block(p, BLACK, (-0.012, 3.20, 1.00), (0.012, 3.24, 1.22))
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Vehicles/Traffic")
