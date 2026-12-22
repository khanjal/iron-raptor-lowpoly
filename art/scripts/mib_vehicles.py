"""The plain black agency sedan: nothing written on it, smoked glass, and cold green lamps hidden until the game lights them.

Run:  blender --python art/scripts/mib_vehicles.py
Sizes and parts are in docs/assets/briefs/emergency-lights.md. Built on fresh_sedans.Police's body. The lamps of each side are one
node (Light_L, Light_R), modelled unlit; a light marker on every lamp names its node. agency_cars.py builds the other agency
vehicles from the pieces here.
"""

import sys
from contextlib import contextmanager
from pathlib import Path

from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_build
import fresh_sedans as sedans
import fresh_vehicles as fv
import props_lib
import vehicle_lamps as lamp

NAME = "GV_Police_MIB_Sedan_01"
PAINT, SMOKED, HOUSING = "rubber_b", "clear_smoke", "black"
SEATS = "shadow"
CHROME, CHROME_HELD = "fabric_grey", "wood_light"  # the thin dark chrome line; built in a stand-in colour, since CHROME is also the seats' cloth
HEADLAMP = "metal_galv"                            # a clear lens, unlit
FORWARD, SCREEN_AIM, BACK = (0.0, -1.0, -0.45), (0.0, -1.0, -0.3), (0.0, 1.0, -0.2)


class Plain(sedans.Police):
    """The police body with no star, bar, push bar or spotlight, every bright fitting dark, and the hidden lamps."""
    body = PAINT
    door_colour = None
    roof_colour = None
    lift = 0.0                                     # how much higher than a sedan's the nose sits
    bumper_colour = HOUSING
    lens = {"L": "book_green", "R": "book_green"}
    glow = {"L": "green", "R": "green"}
    shelf = (1.27, 1.32, 0.948, 0.990)             # y from, y to, z from, z to of the lamps that face back

    def door_paint(self, front):
        return sedans.Sedan.door_paint(self, front)

    def face(self):
        p, hw, up = self.p, self.hw, self.lift
        fv.span(p, HOUSING, -0.36, 0.36, -2.41, -2.39, 0.53 + up, 0.79 + up)
        for z in (0.58, 0.66, 0.74):
            fv.plate(p, fv.DARK, -0.34, 0.34, -2.416, z + up - 0.012, z + up + 0.012, -1)
        for s in (-1, 1):
            fv.span(p, HOUSING, s * 0.45, s * 0.81, -2.408, -2.385, 0.62 + up, 0.77 + up)
            fv.plate(p, HEADLAMP, s * 0.48, s * 0.78, -2.414, 0.645 + up, 0.745 + up, -1)
        self.dark_bumper(-2.395, -1, hw + 0.015)
        fv.span(p, HOUSING, -0.80, 0.80, -2.38, -2.33, 0.28, 0.42)

    def dark_bumper(self, y, way, half):
        """fresh_vehicles.bumper in the dark trim: a bar standing proud on two irons, with the chrome line along it."""
        near, far = sorted((y + way * 0.022, y + way * 0.075))
        fv.span(self.p, self.bumper_colour, -half, half, near, far, 0.37, 0.50)
        start, end = sorted((y + way * 0.068, y + way * 0.082))
        fv.span(self.p, CHROME_HELD, -half + 0.01, half - 0.01, start, end, 0.462, 0.484)
        for x in (-0.5, 0.5):
            start, end = sorted((y - way * 0.02, y + way * 0.026))
            fv.span(self.p, HOUSING, x - 0.05, x + 0.05, start, end, 0.393, 0.47)     # below the body panel's foot

    def tail(self):
        p, hw = self.p, self.hw
        self.dark_bumper(2.395, 1, hw + 0.012)
        fv.span(p, HOUSING, -0.80, 0.80, 2.30, 2.37, 0.30, 0.42)
        fv.plate(p, fv.DARK, -0.2, 0.2, 2.408, 0.52, 0.68, 1)                 # a blank plate
        self.tail_lamps()

    def tail_lamps(self):
        for s in (-1, 1):
            fv.span(self.p, HOUSING, s * 0.50, s * 0.86, 2.39, 2.412, 0.57, 0.73)
            fv.plate(self.p, fv.RED, s * 0.52, s * 0.84, 2.418, 0.59, 0.71, 1)

    def fittings(self):
        for s, side in ((1, "L"), (-1, "R")):
            self.lamps(s, side)

    def lamps(self, s, side):
        """One side's three lamps as one node: in the grille, at the top of the windshield, and looking out of the back."""
        p, lens, top, up = self.p, self.lens[side], self.ceiling, self.lift
        y0, y1, z0, z1 = self.shelf
        with lamp.node(p, side, (s * 0.27, 0.0, 0.9)):
            fv.span(p, HOUSING, s * 0.06, s * 0.28, -2.428, -2.412, 0.682 + up, 0.736 + up)
            fv.plate(p, lens, s * 0.07, s * 0.27, -2.431, 0.692 + up, 0.726 + up, -1)
            fv.span(p, HOUSING, s * 0.13, s * 0.45, -0.50, -0.45, top - 0.083, top + 0.0015)      # hung under the roof's front edge
            fv.plate(p, lens, s * 0.14, s * 0.44, -0.503, top - 0.076, top - 0.032, -1)
            fv.span(p, HOUSING, s * 0.13, s * 0.45, y0, y1, z0, z1)
            fv.plate(p, lens, s * 0.14, s * 0.44, y1 + 0.003, z0 + 0.008, min(z1 - 0.006, z0 + 0.06), 1)
        colour = self.glow[side]
        lamp.marker(p, "Grille", side, (s * 0.17, -2.44, 0.709 + up), colour, 2.5, 0.05, FORWARD, 0.8)
        lamp.marker(p, "Screen", side, (s * 0.29, -0.515, top - 0.054), colour, 2.5, 0.15, SCREEN_AIM, 0.5)
        lamp.marker(p, "Shelf", side, (s * 0.29, y1 + 0.015, z0 + 0.034), colour, 1.5, 0.1, BACK, 0.6)


def smoke(p):
    """Every pane in smoked glass instead of clear, black seats, so that the cabin does not show up pale through it, and the chrome
    in its own colour."""
    for meshes in (p.parts, *(group["parts"] for group in p.groups.values())):
        for old, new in ((fv.GLASS, SMOKED), (fv.CUSHION, SEATS), (CHROME_HELD, CHROME)):
            if old in meshes:
                meshes[new] = meshes.pop(old)


@contextmanager
def chrome_windows():
    """While this holds, every window seal gets a thin chrome line laid along its outer face."""
    seal = fv.frame

    def lined(p, colour, points, w):
        seal(p, colour, points, w)
        pts = [Vector(q) for q in points]
        middle = sum(pts, Vector((0.0, 0.0, 0.0))) / len(pts)
        normal = sum(((a - middle).cross(b - middle) for a, b in zip(pts, pts[1:] + pts[:1])), Vector((0.0, 0.0, 0.0))).normalized()
        if normal.dot(middle - Vector((0.0, 0.4, 0.8))) < 0:
            normal = -normal
        seal(p, CHROME_HELD, [q + normal * (w / 2 - 0.002) for q in pts], 0.012)

    fv.frame = lined
    try:
        yield
    finally:
        fv.frame = seal


def plain_car(cls, name):
    """An unmarked car of class cls: chrome-lined smoked windows."""
    with chrome_windows():
        p = cls(name).build()
    smoke(p)
    return p


def mib_sedan(name=NAME):
    return plain_car(Plain, name)


if __name__ == "__main__":
    fresh_build.MODELS[NAME] = mib_sedan
    _, coll = fresh_build.build(NAME)
    props_lib.common.export_fbx(coll, f"Assets/Art/Global/Vehicles/Police/{NAME}.fbx")
    props_lib.write_interactions()
