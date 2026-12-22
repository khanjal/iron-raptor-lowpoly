"""The cab kit of the later trucks (road_trucks2.py, road_trucks3.py): a flat-walled cab a 2.3 m person sits in, and its fittings.

Faces -Y, the driver at +X. A Cab gives the stations; floor to belt 0.81, belt to the inner roof 0.60, the hip 0.445 above the floor
and 0.92 behind the firewall, so every truck seats the same person. The doors are moving parts hinged at their front edges.

  part        where (from the Cab's numbers)                      carried by
  side walls  x wall..x, front..back, floor-0.15..belt            sill, jambs, firewall, back wall
  doors       x, door0..door0+door_len, floor-0.05..roof-0.06     pins on the sill, knuckles
  screen      front+0.02 raked 0.125, belt..roof                  cowl and roof
  roof        front+0.085..back, roof..roof+0.09                  pillars and back wall
  inside      floor, dash, wheel, pedals, lever, two air seats    floor and firewall
"""

import math
import sys
from dataclasses import dataclass
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))

import bpy  # noqa: E402,F401  (bpy before mathutils)
from mathutils import Vector as V  # noqa: E402

import appliance_kit as kit  # noqa: E402
import fresh_lib as lib  # noqa: E402
import fresh_vehicles as fv  # noqa: E402
import road_trucks as rt  # noqa: E402

box, pipe = rt.box, rt.pipe


@dataclass(frozen=True)
class Cab:
    """The stations of one truck's cab: half width, firewall and back face, floor, colors and the stripe's two heights."""
    x: float
    front: float
    back: float
    floor: float
    body: str
    stripe: str
    band: tuple
    door_len: float = 1.06
    hip_x: float = 0.55

    @property
    def wall(self):
        return self.x - 0.06

    @property
    def belt(self):
        return self.floor + 0.81

    @property
    def roof(self):
        """The inner face of the roof."""
        return self.floor + 1.41

    @property
    def top(self):
        return self.roof + 0.09

    @property
    def low(self):
        return self.floor - 0.15

    @property
    def sill(self):
        return self.floor - 0.05

    @property
    def door0(self):
        return self.front + 0.13

    @property
    def door1(self):
        return self.door0 + self.door_len

    @property
    def hip(self):
        return (self.hip_x, self.front + 0.92, self.floor + fv.SEAT_DROP)

    def screen_y(self, z):
        """Where the windscreen's face is at height z."""
        return self.front + 0.019 + (z - self.belt) * 0.125


# ===== walls and doors ============================================================================================================
def panel(p, c, s, y0, y1, z0, z1, inside=None, x_in=None):
    """An upright side panel on side s with the stripe cut into it; `inside` colors its inner face."""
    levels = sorted({z0, z1} | {z for z in c.band if z0 < z < z1})
    rings = [[(s * c.x, y0, z), (s * c.x, y1, z), (s * (x_in or c.wall), y1, z), (s * (x_in or c.wall), y0, z)] for z in levels]
    colors = [c.stripe if c.band[0] <= (a + b) / 2 <= c.band[1] else c.body for a, b in zip(levels, levels[1:])]
    rt.faceted(p, rings, lambda i, k: inside if inside and k == 2 else colors[i])


def _jamb(p, c, s, y0, y1, tie0, tie1):
    """The return behind a shut door's seam, tied to the wall beside it."""
    front = tie0 < y0 + 0.02
    near, far = (y0, y1) if front else (y1, y0)
    inner, lip = c.wall - 0.016, c.wall - 0.004
    edge = tie1 if front else tie0
    outline = [(inner, near), (c.wall + 0.0004, near), (c.wall + 0.0004, edge), (lip, edge), (lip, far), (inner, far)]
    rt.plan_prism(p, rt.BLK, [(s * x, y) for x, y in outline], c.sill, c.belt - 0.0045)


def _upper_back(p, c, s, y0, window):
    """The wall above the belt behind a door, round a window (y0, y1, z0, z1) if it has one."""
    x_in, x_out, y1 = s * (c.wall - 0.05), s * (c.x - 0.042), c.back - 0.001
    z0, z1 = c.belt - 0.002, c.roof - 0.059

    def lined(a, b, low, high):
        rings = [[(x_out, a, z), (x_out, b, z), (x_in, b, z), (x_in, a, z)] for z in (low, high)]
        rt.faceted(p, rings, lambda i, k: rt.LINER if k == 2 else c.body)

    if not window:
        lined(y0, y1, z0, z1)
        return
    wy0, wy1, wz0, wz1 = window
    lined(y0, wy0, z0, z1)
    lined(wy1, y1, z0, z1)
    lined(wy0 - rt.EPS, wy1 + rt.EPS, z0, wz0)
    lined(wy0 - rt.EPS, wy1 + rt.EPS, wz1, z1)
    hole = [(wy0 + 0.045, wz0 + 0.045), (wy1 - 0.045, wz0 + 0.045), (wy1 - 0.045, wz1 - 0.045), (wy0 + 0.045, wz1 - 0.045)]
    rt._window_side(p, s, c.x - 0.036, fv.rect(wy0 - 0.008, wy1 + 0.008, wz0 - 0.008, wz1 + 0.008), hole)


def side(p, c, s, window=None):
    """The fixed bodywork round a door: sliver ahead, sill under, rear wall above and below the belt, pillar and roof rail."""
    d0, d1 = c.door0, c.door1
    panel(p, c, s, c.front, d0 - fv.DOOR_R - fv.GAP, c.low, c.belt)
    panel(p, c, s, d1 + 0.003, c.back, c.low, c.belt, inside=rt.CABIN)
    box(p, c.body, s * c.wall, s * c.x, d0 - fv.DOOR_R - fv.GAP - rt.EPS, d1 + 0.003 + rt.EPS, c.low, c.sill - 0.003)
    outer, inner, lip = c.x - 0.042, c.wall - 0.05, c.wall - 0.012
    rings = [[V((s * x, y, z)) for x, y in ((inner, c.screen_y(z) - 0.012), (outer, c.screen_y(z) - 0.012), (outer, back), (lip, back),
                                            (lip, back + 0.012), (inner, back + 0.012))]
             for z, back in ((c.belt - 0.008, d0 - 0.002), (c.roof + 0.002, d0 + 0.028))]
    kit.skin(p, rings, c.body)
    box(p, c.body, s * (c.wall - 0.05), s * outer, d0 + 0.022, c.back - 0.001, c.roof - 0.06, c.roof + 0.001)
    _upper_back(p, c, s, d1 + 0.001, window)
    # a lip behind the door's window frame, so that no daylight shows between it and the wall
    box(p, c.body, s * (c.wall - 0.05), s * (c.x - 0.071), d1 - 0.012, d1 + 0.002, c.belt - 0.002, c.roof - 0.059)
    _jamb(p, c, s, d0 - 0.055, d0 + 0.04, d0 - 0.055, d0 - 0.04)
    _jamb(p, c, s, d1 - 0.04, d1 + 0.04, d1 + 0.02, d1 + 0.04)
    pipe(p, rt.HARDWARE, [(s * (c.x - 0.005), d1 + 0.10, c.floor + 0.15), (s * (c.x + 0.045), d1 + 0.10, c.floor + 0.20),
                          (s * (c.x + 0.045), d1 + 0.10, c.belt + 0.22), (s * (c.x - 0.05), d1 + 0.10, c.belt + 0.30)], 0.022)


def door(p, c, s, on=None):
    """A flat cab door on an upright hinge: skin with the stripe, card, window in its frame and handle."""
    letter = "L" if s > 0 else "R"
    x, d0, d1 = c.x - fv.DOOR_R, c.door0, c.door1
    shoulder = c.belt - 0.14
    rt.pin(p, (s * x, d0, 0.0), "z", c.sill - 0.004, c.sill + 0.001)
    with p.part(f"Door_F{letter}", pivot=(s * x, d0, c.floor + 0.31), kind=rt.HINGE, axis="z", limit=-72.0 * s, on=on):
        panel(p, c, s, d0, d1, c.sill, c.belt)
        rt.hinge(p, "z", (s * x, d0, (c.sill + shoulder) / 2), fv.DOOR_R, shoulder - c.sill, (-0.27, 0.27), c.body, (0, -1, 0))
        top = c.roof - 0.0602
        outline = [(d0 + 0.001, c.belt - 0.004), (d1, c.belt - 0.004), (d1, top), (d0 + 0.0275, top)]
        hole = [(d0 + 0.09, c.belt + 0.045), (d1 - 0.06, c.belt + 0.045), (d1 - 0.06, top - 0.05), (d0 + 0.12, top - 0.05)]
        rt._window_side(p, s, c.x - 0.043, outline, hole)
        box(p, rt.CABIN, s * (c.wall - 0.022), s * (c.wall + 0.001), d0 + 0.07, d1 - 0.07, c.floor + 0.05, shoulder)
        box(p, rt.HARDWARE, s * (c.x - 0.001), s * (c.x + 0.028), d1 - 0.21, d1 - 0.07, c.belt - 0.32, c.belt - 0.27)


def screen(p, c, post=0.028, inset_top=0.0):
    """A two-piece screen in black seals with its center post and wipers; `post` is half the gap between the panes."""
    z0, z1 = c.belt - 0.005, c.roof - 0.005 - inset_top
    hw = c.wall - 0.045
    for s in (-1, 1):
        outline = [(s * post, z0), (s * hw, z0), (s * (hw - 0.003), z1), (s * post, z1)]
        hole = [(s * (post + 0.037), z0 + 0.043), (s * (hw - 0.04), z0 + 0.043), (s * (hw - 0.045), z1 - 0.038),
                (s * (post + 0.037), z1 - 0.038)]
        rt.slab_face(p, rt.BLK, outline, lambda u, v: (u, c.screen_y(v), v), (0, -1, 0), (0, 0.028, 0), [(None, hole)])
        rt.slab_face(p, rt.GLASS, kit.inset(hole, -0.008), lambda u, v: (u, c.screen_y(v) + 0.012, v), (0, -1, 0), (0, 0.006, 0))
        pipe(p, rt.BLK, [(s * 0.62 * hw, c.front + 0.017, c.belt - 0.008), (s * 0.5 * hw, c.screen_y(c.belt + 0.07) - 0.018, c.belt + 0.07),
                         (s * 0.2 * hw, c.screen_y(c.belt + 0.27) - 0.014, c.belt + 0.27)], 0.011, n=3)
    half = post + 0.002
    rings = [[(-half, c.screen_y(z) - 0.01, z), (half, c.screen_y(z) - 0.01, z), (half, c.screen_y(z) + 0.05, z),
              (-half, c.screen_y(z) + 0.05, z)] for z in (c.belt - 0.03, c.roof + 0.002)]
    fv.hexa(p, c.body, *rings)
    if inset_top:
        box(p, c.body, -c.wall + 0.012, c.wall - 0.012, c.screen_y(z1) - 0.008, c.screen_y(z1) + 0.04, z1 - 0.004, c.roof + 0.001)


def nose_band(p, c, y0, y1, z0, z1):
    """A wall across the cab's face with the stripe in it."""
    hw = c.wall + 0.001
    levels = sorted({z0, z1} | {z for z in c.band if z0 < z < z1})
    rings = [[(-hw, y0, z), (hw, y0, z), (hw, y1, z), (-hw, y1, z)] for z in levels]
    colors = [c.stripe if c.band[0] <= (a + b) / 2 <= c.band[1] else c.body for a, b in zip(levels, levels[1:])]
    rt.faceted(p, rings, lambda i, k: colors[i])


def front_wall(p, c):
    """Firewall and cowl under the screen, the stripe carried round the nose, and the dark kick panel inside."""
    nose_band(p, c, c.front + 0.0008, c.front + 0.07, c.low, c.belt - 0.04)
    cowl = [(c.front - 0.0002, c.belt - 0.06), (c.front - 0.0002, c.belt - 0.008), (c.front + 0.06, c.belt + 0.002),
            (c.front + 0.071, c.belt - 0.06)]
    rt.side_prism(p, c.body, cowl, -c.wall - 0.012, c.wall + 0.012)
    box(p, rt.CABIN, -c.wall + rt.EPS, c.wall - rt.EPS, c.front + 0.069, c.front + 0.076, c.floor - 0.001, c.belt - 0.218)


def back_wall(p, c, half=0.40, z0=None, z1=None):
    """The back of the cab with its window, lined inside."""
    low, high = z0 or c.belt + 0.08, z1 or c.roof - 0.14
    hole = [(-half, low), (half, low), (half, high), (-half, high)]
    y = c.back - 0.0008
    rt.slab_face(p, c.body, fv.rect(-c.wall - 0.001, c.wall + 0.001, c.low, c.roof + 0.001), lambda u, v: (u, y, v), (0, 1, 0),
                 (0, -0.05, 0), [(None, hole)])
    rt.slab_face(p, rt.LINER, fv.rect(-c.wall + 0.0005, c.wall - 0.0005, c.floor - 0.001, c.roof - 0.012),
                 lambda u, v: (u, y - 0.049, v), (0, -1, 0), (0, -0.011, 0), [(None, kit.inset(hole, -0.004))])
    rt.slab_face(p, rt.GLASS, kit.inset(hole, -0.008), lambda u, v: (u, y - 0.024, v), (0, 1, 0), (0, -0.006, 0))
    ring = kit.inset(hole, -0.03)
    seal = kit.inset(hole, 0.004)
    rt.slab_face(p, rt.BLK, ring, lambda u, v: (u, y + 0.006, v), (0, 1, 0), (0, -0.012, 0), [(None, seal)])


def floor_and_roof(p, c, crown=0.0):
    """The floor, the roof with chamfered or crowned edges, and the headliner."""
    box(p, rt.CABIN, -c.wall + rt.EPS, c.wall - rt.EPS, c.front + 0.068, c.back - 0.058, c.floor - 0.08, c.floor)
    lo, y0, y1 = c.x - 0.042, c.front + 0.085, c.back
    if crown:
        rows = ((y0, c.roof, lo), (c.front + 0.13, c.top - 0.02, lo - 0.05), (c.front + 0.30, c.top + crown * 0.6, lo - 0.14),
                (c.front + 0.62, c.top + crown, lo - 0.22), (y1 - 0.45, c.top + crown, lo - 0.20), (y1 - 0.10, c.top, lo - 0.10),
                (y1, c.roof + 0.05, lo - 0.04))
        rings = [[V((x, y, z)) for x, z in ((-lo, c.roof), (lo, c.roof), (lo, c.roof + 0.02), (half, z - 0.03), (half * 0.55, z),
                                            (-half * 0.55, z), (-half, z - 0.03), (-lo, c.roof + 0.02))] for y, z, half in rows]
        kit.skin(p, rings, c.body)
    else:
        low = [(-lo, y0), (lo, y0), (lo, y1 + 0.004), (-lo, y1 + 0.004)]
        high = [(-lo + 0.07, y0 + 0.075), (lo - 0.07, y0 + 0.075), (lo - 0.07, y1 + 0.004), (-lo + 0.07, y1 + 0.004)]
        fv.hexa(p, c.body, [(x, y, c.roof) for x, y in low], [(x, y, c.top) for x, y in high])
    box(p, rt.LINER, -lo + 0.066, lo - 0.066, c.front + 0.15, c.back - 0.07, c.roof - 0.014, c.roof + 0.001)


def mirror(p, c, s, reach=0.25):
    """A west-coast mirror on two arms from the cab's front corner."""
    x, y = c.x + reach, c.front - 0.04
    pipe(p, rt.HARDWARE, [(s * (c.x - 0.05), c.front + 0.07, c.belt + 0.44), (s * x, y, c.belt + 0.44), (s * x, y, c.belt + 0.34)], 0.024)
    pipe(p, rt.HARDWARE, [(s * (c.x - 0.03), c.front + 0.06, c.belt - 0.20), (s * x, y, c.belt - 0.24), (s * x, y, c.belt - 0.14)], 0.024)
    box(p, rt.HARDWARE, s * (x - 0.08), s * (x + 0.09), y - 0.04, y + 0.03, c.belt - 0.16, c.belt + 0.36)
    box(p, rt.MIRROR_GLASS, s * (x - 0.065), s * (x + 0.075), y + 0.026, y + 0.034, c.belt - 0.135, c.belt + 0.335)


# ===== inside =====================================================================================================================
def dash(p, c):
    """A wide dash with the driver's gauges under a brow, and the console down to the floor."""
    y0, y1, z0, z1 = c.front + 0.065, c.front + 0.26, c.belt - 0.22, c.belt - 0.005
    hw = c.wall - 0.05
    box(p, rt.CABIN, -hw, hw, y0, y1, z0, z1)
    marks = []
    for gx, gz, r, turn in ((c.hip_x - 0.11, z1 - 0.10, 0.06, 120), (c.hip_x + 0.05, z1 - 0.10, 0.06, 70),
                            (c.hip_x + 0.20, z1 - 0.105, 0.035, 60)):
        marks += rt._gauges(gx, gz, r, turn)
    rt.slab_face(p, rt.PANEL, fv.rect(c.hip_x - 0.28, c.hip_x + 0.28, z1 - 0.195, z1 - 0.01), lambda u, v: (u, y1 + 0.011, v),
                 (0, 1, 0), (0, -0.014, 0), marks)
    box(p, rt.CABIN, c.hip_x - 0.29, c.hip_x + 0.29, y1 - 0.005, y1 + 0.045, z1 - 0.02, z1 + 0.015)
    box(p, rt.PANEL, -c.hip_x - 0.20, -c.hip_x + 0.20, y1 - 0.001, y1 + 0.006, z0 + 0.04, z1 - 0.05)
    box(p, rt.CABIN, -0.20, 0.18, y0, c.front + 0.24, c.floor - 0.002, z0 + 0.002)


def controls(p, c):
    """A big flat steering wheel on its column, three pedals and a tall gear lever."""
    center = V((c.hip_x, c.front + 0.50, c.belt))
    lean = math.radians(58)
    across, up = V((1, 0, 0)), V((0, -math.sin(lean), math.cos(lean)))
    ring = [center + (across * math.cos(math.tau * k / 10) + up * math.sin(math.tau * k / 10)) * 0.23 for k in range(10)]
    lib.sweep(p, rt.GRIP, ring, 0.021, n=3, closed=True)
    pipe(p, rt.GRIP, [center - across * 0.227, center + across * 0.227], 0.016)
    pipe(p, rt.GRIP, [center - up * 0.005, center - up * 0.227], 0.016)
    pipe(p, rt.GRIP, [center - up.cross(across) * 0.03, center + up.cross(across) * 0.03], 0.065, n=6)
    pipe(p, rt.DARK, [center, (c.hip_x, c.front + 0.24, c.belt - 0.16)], 0.045)
    for dx, wide in ((0.10, 0.08), (-0.02, 0.07), (-0.12, 0.05)):
        box(p, rt.RUBBER, c.hip_x + dx - wide / 2, c.hip_x + dx + wide / 2, c.front + 0.0695, c.front + 0.13,
            c.floor + 0.04, c.floor + 0.13)


def gear_lever(p, c, x=0.12, foot=None):
    """A tall lever in its boot, from the floor or from `foot` (the engine hump)."""
    z, y = foot or c.floor, c.front + 0.64
    lib.lathe(p, rt.RUBBER, [(z - 0.002, 0.085), (z + 0.14, 0.025)], centre=(x, y), n=6)
    knob = (x + 0.05, y + 0.12, c.floor + 0.68)
    pipe(p, rt.HARDWARE, [(x, y, z + 0.12), (x + 0.02, y + 0.04, c.floor + 0.41), knob], 0.022)
    lib.lathe(p, rt.GRIP, [(knob[2] - 0.03, 0.025), (knob[2] + 0.02, 0.048), (knob[2] + 0.08, 0.025)], centre=knob[:2], n=6)


def air_seat(p, c, s, part=None):
    """An air-ride seat: base, bellows, cushion, tall back with headrest and two armrests, and its hip marker."""
    x, y, z = s * c.hip[0], c.hip[1], c.hip[2]
    seat = z - fv.CUSHION_DROP
    box(p, rt.DARK, x - 0.22, x + 0.22, y - 0.22, y + 0.22, c.floor - 0.002, c.floor + 0.04)
    box(p, rt.SPRING, x - 0.17, x + 0.17, y - 0.17, y + 0.17, c.floor + 0.038, seat - 0.10)
    rt.side_prism(p, rt.CUSHION, [(y - 0.29, seat - 0.105), (y - 0.29, seat - 0.02), (y - 0.20, seat), (y + 0.22, seat),
                                  (y + 0.22, seat - 0.105)], x - 0.27, x + 0.27)
    fv.seat_back(p, x, y, z, 0.48, 0.55, 0.86)
    for way in (-1, 1):
        box(p, rt.CABIN, x + way * 0.235, x + way * 0.30, y - 0.10, y + 0.26, z + 0.15, z + 0.21)
    n = 1 if s > 0 else 2
    fv.mark(p, "seats", f"Seat_{n}", (x, y, z), (0.5, 0.5, 1.08), part)
    fv.FACTS[p.name]["seats"][-1]["facing"] = 0


def interior(p, c, part=None, lever_foot=None):
    """Dash, controls and both seats, tagged as the cabin."""
    with fv.tag(p, "cabin"):
        dash(p, c)
        controls(p, c)
        gear_lever(p, c, foot=lever_foot)
        for s in (-1, 1):
            air_seat(p, c, s, part)


# ===== chassis pieces =============================================================================================================
def rear_end(p, y, z=0.76, flap_x=1.16, flap_top=0.975):
    """The last cross member with its lamps and plate at y, and the mud flaps behind it."""
    box(p, rt.DARK, -0.52, 0.52, y - 0.045, y - 0.0105, z, z + 0.18)
    for s in (-1, 1):
        for k in range(2):
            rt.lamp(p, rt.TAIL if k else rt.AMBER, "y", y + 0.011, 0.024, (s * (0.27 + 0.14 * k), z + 0.09), 0.065)
        rt.mud_flap(p, s, y + 0.035, x1=flap_x, z1=flap_top)
    rt.slab_face(p, rt.PLATE, fv.rect(-0.16, 0.16, z + 0.01, z + 0.17), lambda u, v: (u, y - 0.001, v), (0, 1, 0), (0, -0.01, 0),
                 [(rt.CABIN, fv.rect(-0.12, 0.12, z + 0.07, z + 0.11))])


def hinge_irons(p, pivot, z_foot):
    """The two fixed irons at the ends of a tipping body's barrel, each with the pin that carries it."""
    y, z = pivot[1], pivot[2]
    for s in (-1, 1):
        box(p, rt.DARK, s * 0.462, s * 0.50, y - 0.012, y + 0.085, z_foot, z + 0.012)
        rt.pin(p, (0.0, y, z), "x", s * 0.459, s * 0.463)


def mounts(p, ys, z_low, z_high):
    """Body mounts across the rails under a floor."""
    for y in ys:
        box(p, rt.SPRING, -0.52, 0.52, y - 0.06, y + 0.06, z_low, z_high)


def wheel_pairs(p, ys, names="MR", **size):
    """Dual wheels both sides on each axle in ys."""
    for y, name in zip(ys, names):
        for s, letter in rt.SIDES:
            rt.dual_wheels(p, f"Wheel_{name}{letter}", s, y, **size)


def locker(p, c_body, s, y0, y1, z0, z1, x_in, x_out, role, on=None, latch=True):
    """A side compartment from x_in out to x_out (side s) with a door hinged along its top, open inside; `role` names the door."""
    deep, rim = 0.03, 0.045
    box(p, rt.STORE, s * x_in, s * (x_in + deep), y0 + 0.001, y1 - 0.001, z0 + 0.001, z1 - 0.001)
    for low, high in ((z0, z0 + deep), (z1 - deep, z1)):
        box(p, c_body, s * (x_in + deep - rt.EPS), s * (x_out - deep + rt.EPS), y0, y1, low, high)
    for a, b in ((y0, y0 + deep), (y1 - deep, y1)):
        box(p, c_body, s * (x_in + deep - 0.002), s * (x_out - deep + 0.002), a, b, z0 + deep - rt.EPS, z1 - deep + rt.EPS)
    outline = fv.rect(y0, y1, z0, z1)
    hole = fv.rect(y0 + rim, y1 - rim, z0 + rim, z1 - rim)
    rt.slab_face(p, c_body, outline, lambda u, v: (s * x_out, u, v), (s, 0, 0), (-s * deep, 0, 0), [(None, hole)])
    x, radius = x_out - 0.015, 0.015
    pivot = (s * x, (y0 + y1) / 2, z1 - rim - radius - 0.003)
    a, b = y0 + rim + 0.003, y1 - rim - 0.003
    rt.pin(p, pivot, "y", a - 0.005, a + 0.001)
    with p.part(role, pivot=pivot, kind=rt.HINGE, axis="y", limit=-90.0 * s, on=on):
        rt.hinge(p, "y", pivot, radius, b - a, (), c_body, (0, 0, 1))
        low = z0 + rim + 0.003
        seam = [(rt.BLK, fv.rect(a + 0.018, b - 0.018, low + 0.018, pivot[2] - 0.022)),
                (c_body, fv.rect(a + 0.030, b - 0.030, low + 0.030, pivot[2] - 0.034))]
        rt.slab_face(p, c_body, fv.rect(a, b, low, pivot[2]), lambda u, v: (s * x_out, u, v), (s, 0, 0), (-s * 2 * radius, 0, 0), seam)
        if latch:
            mid = (a + b) / 2
            box(p, rt.HARDWARE, s * (x_out - 0.001), s * (x_out + 0.022), mid - 0.06, mid + 0.06, z0 + rim + 0.04, z0 + rim + 0.07)
    return pivot
