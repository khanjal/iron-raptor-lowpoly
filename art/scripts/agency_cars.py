"""The other agency vehicles: the MIB and FBI SUVs, the deputy's SUV and the state police sedan.

Run:  blender --python art/scripts/agency_cars.py
Sizes and parts are in docs/assets/briefs/emergency-lights.md. The SUVs are the sedan's platform (fresh_sedans) with a higher body,
bigger wheels, a long roof, a side window over the load floor and a rear gate that lifts.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_build
import fresh_sedans as sedans
import fresh_vehicles as fv
import mib_vehicles as mib
import props_lib
import vehicle_lamps as lamp

GATE_Y = 2.335                                    # where the roof ends and the rear gate hangs


class SuvShape:
    """What makes the sedan's platform an SUV. Mixed in before the police or plain class."""
    ceiling, roof_top = 1.80, 1.83
    wheel_r, wheel_w = 0.38, 0.28
    belt = [(-2.40, 1.01), (-2.05, 1.08), (-0.95, 1.14), (1.53, 1.14), (2.25, 1.13), (2.40, 1.12)]
    lift = 0.14
    duct_z = 0.85                                # the air duct meets the filter, not the taller hood
    shelf = (2.24, 2.29, 1.66, 1.8015)           # the back lamps hang under the rear header
    post_colour = fv.BLK

    def screen(self):
        return (-0.928, 1.135), (-0.52, self.ceiling - 0.008)

    def pillars(self, s):
        p, hw, body, top = self.p, self.hw, self.body, self.ceiling
        low = fv.interp(self.belt, -0.78)
        fv.screen_pillar(p, body, s, self.screen(), (hw - 0.095, hw - 0.205), ((hw - 0.025, -0.78, low), (hw - 0.145, -0.45, top - 0.045)), 0.04)
        b = sedans.R_DOOR - fv.DOOR_R - fv.GAP - 0.03
        fv.side_body(p, body, s * hw, b, b + 0.03, 0.23, self.belt)
        fv._rod(p, self.post_colour, (s * (hw - 0.16), b + 0.015, 0.24), (s * (hw - 0.16), b + 0.015, 1.14), 0.05)
        fv._rod(p, self.post_colour, (s * (hw - 0.155), b + 0.015, 1.13), (s * (hw - 0.19), b + 0.015, top - 0.005), 0.05)
        fv.belt_strap(p, s, (hw - 0.19, b + 0.015, 0.36), (hw - 0.203, b + 0.015, 1.50))
        for y_low, y_high in (((0.898, 1.035), (0.945, 1.06)), ((2.25, 2.40), (2.215, GATE_Y))):      # the middle and rear posts
            post = [(hw - 0.04, y_low[0], 1.12), (hw - 0.02, y_low[1], 1.12), (hw - 0.17, y_high[1], top), (hw - 0.17, y_high[0], top)]
            fv.hexa(p, body, [(s * x, y, z) for x, y, z in post], [(s * (x - 0.045), y, z) for x, y, z in post])
        self.quarter_window(s)

    def quarter_window(self, s):
        """The fixed window beside the load floor."""
        p, hw, top = self.p, self.hw, self.ceiling - 0.045
        quad = [(s * (hw - 0.025), 1.035, fv.interp(self.belt, 1.035)), (s * (hw - 0.145), 1.06, top),
                (s * (hw - 0.145), 2.21, top), (s * (hw - 0.025), 2.25, fv.interp(self.belt, 2.25))]
        fv.frame(p, fv.BLK, quad, 0.045)
        p.poly(fv.GLASS, [(x - s * 0.006, y, z) for x, y, z in quad], facing=(s, 0, 0))

    def glasshouse(self):
        p, hw, top = self.p, self.hw, self.ceiling
        roof = self.roof_colour or self.body
        fv.pane(p, hw - 0.095, hw - 0.205, *self.screen(), -1)
        x0, x1 = hw - 0.14, hw - 0.20
        with fv.tag(p, "roof"):
            fv.hexa(p, roof, [(-x0, -0.53, top), (x0, -0.53, top), (x0, GATE_Y, top), (-x0, GATE_Y, top)],
                    [(-x1, -0.44, self.roof_top), (x1, -0.44, self.roof_top), (x1, GATE_Y - 0.07, self.roof_top),
                     (-x1, GATE_Y - 0.07, self.roof_top)])
        fv.span(p, fv.BLK, -0.14, 0.14, -0.48, -0.44, top - 0.06, top - 0.001)
        fv._roof_rails(p, roof, x0, -0.53, GATE_Y, top, 0.0225)
        fv.span(p, roof, -x0, x0, GATE_Y - 0.06, GATE_Y - 0.001, top - 0.022, top + 0.0005)       # the header over the gate

    def trunk(self):
        """The load floor behind the rear bench, and the gate."""
        p, hw, belt, body = self.p, self.hw, self.belt, self.body
        fv.span(p, fv.CABIN, -0.83, 0.83, 1.17, 1.20, 0.182, 0.82)
        fv.span(p, fv.CABIN, -0.862, 0.862, 1.17, 2.355, 0.81, 0.84)
        for s in (-1, 1):
            corner = [(2.345, 0.73), (2.40, 0.73), (2.40, fv.interp(belt, 2.40) - 0.004), (2.345, fv.interp(belt, 2.345) - 0.004)]
            fv.prism(p, body, corner, s * 0.795, s * (hw - 0.055))
        fv.span(p, body, -hw + 0.061, hw - 0.061, 2.345, 2.40, 0.40, 0.737)
        self.gate()
        self.tail()
        fv.mark(p, "slots", fv.CARGO_1, (0, 1.76, 0.84), (1.40, 1.00, 0.80))

    def gate(self):
        p, hw, body = self.p, self.hw, self.body
        low, top = fv.interp(self.belt, 2.40), self.ceiling - 0.012
        pivot = (0, GATE_Y + 0.014, top)
        for s in (-1, 1):
            fv.hinge_bracket(p, s * (hw - 0.225), s * (hw - 0.165), pivot, top=0.012)
        with p.part("Liftgate", pivot=pivot, kind=fv.HINGE, axis="x", limit=80.0):
            fv.hinge(p, "Liftgate", "x", pivot, 0.012, 2 * (hw - 0.20), (-0.45, 0.45), body)
            fv.span(p, body, -0.792, 0.792, 2.372, 2.40, 0.745, low - 0.002)
            fv.span(p, fv.TRIM, -0.12, 0.12, 2.398, 2.41, 0.90, 0.93)
            quad = [(-0.79, 2.385, low + 0.015), (-(hw - 0.19), GATE_Y + 0.02, top - 0.03),
                    (hw - 0.19, GATE_Y + 0.02, top - 0.03), (0.79, 2.385, low + 0.015)]
            fv.frame(p, fv.BLK, quad, 0.045)
            p.poly(fv.GLASS, [(x, y - 0.006, z) for x, y, z in quad], facing=(0, 1, 0))


class MibSuv(SuvShape, mib.Plain):
    """The MIB's: the plain car's paint and lamps on the SUV."""


class FbiSuv(SuvShape, mib.Plain):
    body = "navy"
    lens = {"L": "cloth_red", "R": "book_blue"}
    glow = {"L": "red", "R": "blue"}


class Deputy(SuvShape, sedans.Police):
    """The sheriff's livery on the SUV: black with white doors and roof, a star, push bar and roof bar."""
    face_of = mib.Plain.face

    def dark_bumper(self, y, way, half):
        """The plain car's face with the police car's bright bumper."""
        fv.bumper(self.p, half, y, way, 0.36, 0.50)       # the irons stay below the body panel's foot

    def face(self):
        self.face_of()
        self.push_bar()

    def fittings(self):
        self.light_bar()
        self.spotlight()
        self.partition()
        self.radio()

    def spotlight(self):
        fv._rod(self.p, fv.DARK, (0.84, -0.985, 1.12), (0.95, -1.0, 1.25), 0.03)
        self.p.cyl(fv.TRIM, (0.97, -1.0, 1.27), 0.07, 0.11, n=10, axis="y")
        fv.disc(self.p, fv.WHITE, "y", (0.97, -1.056, 1.27), 0.055, 10, -1)


class StatePolice(sedans.Police):
    """The state's car: dark blue with a white roof and a star, the police sedan's fittings."""
    body = "navy"
    door_colour = None
    roof_colour = fv.WHITE


def mib_suv(name="GV_Police_MIB_SUV_01"):
    return mib.plain_car(MibSuv, name)


def fbi_suv(name="GV_Police_FBI_SUV_01"):
    return mib.plain_car(FbiSuv, name)


def deputy(name="GV_Police_Deputy_01"):
    return Deputy(name).build()


def state_police(name="GV_Police_StatePolice_01"):
    return StatePolice(name).build()


BUILDERS = {"GV_Police_MIB_SUV_01": mib_suv, "GV_Police_FBI_SUV_01": fbi_suv, "GV_Police_Deputy_01": deputy,
            "GV_Police_StatePolice_01": state_police}


if __name__ == "__main__":
    fresh_build.MODELS.update(BUILDERS)
    for vehicle in BUILDERS:
        _, built = fresh_build.build(vehicle)
        props_lib.common.export_fbx(built, f"Assets/Art/Global/Vehicles/Police/{vehicle}.fbx")
    props_lib.write_interactions()
