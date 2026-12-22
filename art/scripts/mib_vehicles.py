"""The plain black agency cars: nothing written on them, smoked glass, and cold green lamps hidden until the game lights them.

Run:  blender --python art/scripts/mib_vehicles.py
Sizes and parts are in docs/assets/briefs/emergency-lights.md. Built on fresh_sedans.Police's body. The lamps of each side are one
node (Light_L, Light_R), modelled unlit; a light marker on every lamp names its node.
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

NAME = "GV_Police_MIB_Sedan_01"
PAINT, SMOKED, LENS, HOUSING = "rubber_b", "clear_smoke", "book_green", "black"
SEATS = "shadow"
CHROME, CHROME_HELD = "fabric_grey", "wood_light"  # the thin dark chrome line; built in a stand-in colour, since CHROME is also the seats' cloth
HEADLAMP = "metal_galv"                            # a clear lens, unlit
LAMP_PART = "lamp"                               # the kind of a node the game switches on
REACH = 2.0                                      # m: how far a lamp's light carries


class Plain(sedans.Police):
    """The police body with no star, bar, push bar or spotlight, every bright fitting dark, and the hidden lamps."""
    body = PAINT
    door_colour = None
    roof_colour = None

    def door_paint(self, front):
        return sedans.Sedan.door_paint(self, front)

    def face(self):
        p, hw = self.p, self.hw
        fv.span(p, HOUSING, -0.36, 0.36, -2.41, -2.39, 0.53, 0.79)
        for z in (0.58, 0.66, 0.74):
            fv.plate(p, fv.DARK, -0.34, 0.34, -2.416, z - 0.012, z + 0.012, -1)
        for s in (-1, 1):
            fv.span(p, HOUSING, s * 0.45, s * 0.81, -2.408, -2.385, 0.62, 0.77)
            fv.plate(p, HEADLAMP, s * 0.48, s * 0.78, -2.414, 0.645, 0.745, -1)
        self.dark_bumper(-2.395, -1, hw + 0.015)
        fv.span(p, HOUSING, -0.80, 0.80, -2.38, -2.33, 0.28, 0.42)

    def dark_bumper(self, y, way, half):
        """fresh_vehicles.bumper in the dark trim: a bar standing proud on two irons."""
        near, far = sorted((y + way * 0.022, y + way * 0.075))
        fv.span(self.p, HOUSING, -half, half, near, far, 0.37, 0.50)
        start, end = sorted((y + way * 0.068, y + way * 0.082))
        fv.span(self.p, CHROME_HELD, -half + 0.01, half - 0.01, start, end, 0.462, 0.484)
        for x in (-0.5, 0.5):
            start, end = sorted((y - way * 0.02, y + way * 0.026))
            fv.span(self.p, HOUSING, x - 0.05, x + 0.05, start, end, 0.40, 0.47)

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
        """One side's three lamps as one node: in the grille, at the top of the windshield, on the parcel shelf."""
        p, role = self.p, f"Light_{side}"
        with p.part(role, pivot=(s * 0.27, 0.0, 0.9), kind=LAMP_PART, axis="x", limit=0.0):
            fv.span(p, HOUSING, s * 0.06, s * 0.28, -2.428, -2.412, 0.682, 0.736)
            fv.plate(p, LENS, s * 0.07, s * 0.27, -2.431, 0.692, 0.726, -1)
            fv.span(p, HOUSING, s * 0.13, s * 0.45, -0.50, -0.45, 1.395, 1.4795)      # hung under the roof's front edge
            fv.plate(p, LENS, s * 0.14, s * 0.44, -0.503, 1.402, 1.446, -1)
            fv.span(p, HOUSING, s * 0.13, s * 0.45, 1.27, 1.32, 0.948, 0.990)
            fv.plate(p, LENS, s * 0.14, s * 0.44, 1.323, 0.956, 0.984, 1)
        for where, at in (("Grille", (0.17, -2.44, 0.709)), ("Screen", (0.29, -0.515, 1.424)), ("Shelf", (0.29, 1.335, 0.97))):
            p.emit("light", f"{where}_{side}", pos=(s * at[0], at[1], at[2]), colour="green", range=REACH, intensity=1.0,
                   flicker=False, when="on", shape="point", part=role)


def smoke(p):
    """Every pane in smoked glass instead of clear, and black seats, so that the cabin does not show up pale through it."""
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


def mib_sedan(name=NAME):
    with chrome_windows():
        p = Plain(name).build()
    smoke(p)
    return p


if __name__ == "__main__":
    fresh_build.MODELS[NAME] = mib_sedan
    _, coll = fresh_build.build(NAME)
    props_lib.common.export_fbx(coll, f"Assets/Art/Global/Vehicles/Police/{NAME}.fbx")
    props_lib.write_interactions()
