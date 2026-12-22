"""The wrecked sedan: the family car after a crash into something at its front left corner.

The nose is crumpled and the hood stands up, the windscreen and two door windows are smashed, the front-left tyre is flat, the driver's door
hangs tilted and open, the boot lid does not shut and one rear door is a grey one off another car. Parts and origins as the other sedans.
"""

import math

import bmesh

import fresh_sedans
from fresh_sedans import F_DOOR, R_DOOR, Sedan
from fresh_vehicles import BLK, DARK, DOOR_R, FRONT_DOOR, GAP, GLASS, LAMP, TRIM, AMBER, _rod, bumper, door, grille, inlay, plate, span, window_jambs

FLAT_DROP = 0.09                 # how far the hub of the flat wheel has come down
KINK = -0.35                       # across the nose: the crumple begins here, towards the front left corner
SAG = 0.055                      # how far the free end of the hanging door has dropped


class Wreck(Sedan):
    body = "barn_red"

    def build(self):
        p = super().build()
        self.flatten("Wheel_FL")
        self.crumple()
        self.sag(f"{FRONT_DOOR}L")
        for role, rest in ((f"{FRONT_DOOR}L", -38.0), ("Door_RR", 16.0), ("Hood", -46.0), ("Trunk", 11.0)):
            p.groups[role]["rest"] = rest
        return p

    # ---- damage to what is already built -------------------------------------------------------------------------------------
    def crumple(self):
        """Push the nose back and buckle it, hardest at the front left (+X) corner. One function over every mesh keeps joints together."""
        meshes = [self.p.parts] + [g["parts"] for role, g in self.p.groups.items() if role == "Hood"]
        for parts in meshes:
            for bm in parts.values():
                front = [f for f in bm.faces if min(v.co.y for v in f.verts) < -2.2]
                cut = set(front) | {e for f in front for e in f.edges} | {v for f in front for v in f.verts}
                bmesh.ops.bisect_plane(bm, geom=list(cut), plane_co=(KINK, 0, 0), plane_no=(1, 0, 0))     # so the nose panel bends with its grille
                for v in bm.verts:
                    x, y, z = v.co
                    t = min(max((-1.45 - y) / 0.97, 0.0), 1.0)
                    side = min(max((x - KINK) / 1.25, 0.0), 1.0)
                    if t:
                        v.co = (x - 0.06 * t * side, y + 0.44 * t * t * (0.2 + 0.8 * side),
                                z + 0.13 * math.sin(math.pi * 1.6 * t) * side)

    def sag(self, role):
        for bm in self.p.groups[role]["parts"].values():
            for v in bm.verts:
                v.co.z -= SAG * min(max((v.co.y - F_DOOR - DOOR_R) / 1.0, 0.0), 1.0)

    def flatten(self, role):
        """Let the air out: the wheel drops, and the rubber under it spreads on the road."""
        group = self.p.groups[role]
        group["pivot"].z -= FLAT_DROP
        for bm in group["parts"].values():
            for v in bm.verts:
                z = v.co.z - FLAT_DROP
                off = v.co.x - group["pivot"].x
                if z < 0.02 and abs(off) < self.wheel_w / 2 - 0.02:          # the tread only: the side the hub sits on stays flat
                    v.co.x = group["pivot"].x + off * 1.5
                v.co.z = max(z, 0.0)

    # ---- the face, with a lamp gone ------------------------------------------------------------------------------------------
    def face(self):
        p, hw = self.p, self.hw
        grille(p, 0.32, -2.405, 0.55, 0.75, bars=2)
        for s in (-1, 1):
            span(p, TRIM, s * 0.40, s * 0.75, -2.406, -2.38, 0.615, 0.745)
        plate(p, LAMP, -0.73, -0.42, -2.414, 0.635, 0.725, -1)
        plate(p, BLK, 0.42, 0.73, -2.414, 0.635, 0.725, -1)
        plate(p, AMBER, -0.83, -0.76, -2.408, 0.635, 0.725, -1)
        _rod(p, DARK, (0.55, -2.39, 0.66), (0.68, -2.47, 0.52), 0.014)
        p.cyl(TRIM, (0.69, -2.48, 0.50), 0.055, 0.05, n=8, axis="y")
        bumper(p, hw + 0.012, -2.395, -1, 0.37, 0.50)
        span(p, BLK, -0.80, 0.80, -2.38, -2.33, 0.28, 0.42)

    # ---- smashed glass -------------------------------------------------------------------------------------------------------
    def shards(self, corners, teeth, facing):
        """Broken glass left round an opening given by four corners: a jagged tooth on each edge; teeth are how far in each reaches."""
        mid = [sum(c[i] for c in corners) / 4 for i in range(3)]
        for (a, b), reach in zip(zip(corners, corners[1:] + corners[:1]), teeth):
            for t0, t1, k in ((0.02, 0.40, reach), (0.40, 0.66, reach * 0.35), (0.66, 0.98, reach * 0.7)):
                q0, q1 = ([a[i] + (b[i] - a[i]) * t for i in range(3)] for t in (t0, t1))
                half = [(q0[i] + q1[i]) / 2 for i in range(3)]
                tip = [half[i] + (mid[i] - half[i]) * k for i in range(3)]
                self.p.poly(GLASS, [q0, q1, tip], facing=facing)

    def windscreen(self):
        p, hw = self.p, self.hw
        (y0, z0), (y1, z1) = self.screen()
        low, high = hw - 0.095, hw - 0.205
        corners = [(-low, y0, z0), (low, y0, z0), (high, y1, z1), (-high, y1, z1)]
        for a, b in zip(corners, corners[1:] + corners[:1]):
            _rod(p, BLK, a, b, 0.038)
        self.shards(corners, (0.55, 0.30, 0.70, 0.45), (0, -1, 0))
        for end in ((0.05, 0.45), (0.30, 0.85), (-0.45, 0.30)):
            x, v = end
            _rod(p, "label_white", (-low * 0.8, y0 + (y1 - y0) * 0.12, z0 + (z1 - z0) * 0.12),
                 (x, y0 + (y1 - y0) * v, z0 + (z1 - z0) * v), 0.006)

    def glasshouse(self):
        pane = fresh_sedans.pane

        def front_broken(p, x_low, x_high, low, high, facing_y):
            if facing_y < 0:
                self.windscreen()
            else:
                pane(p, x_low, x_high, low, high, facing_y)
        fresh_sedans.pane = front_broken
        try:
            super().glasshouse()
        finally:
            fresh_sedans.pane = pane

    # ---- doors: two windows gone, one door off another car -------------------------------------------------------------------
    def doors(self, s, side):
        p, hw, belt = self.p, self.hw, self.belt
        top = self.ceiling - 0.045
        x_low, x_high = hw - 0.025, hw - 0.145
        b_front = R_DOOR - DOOR_R - GAP - 0.035
        front = (x_low, x_high, top, (-0.78, -0.45, b_front - 0.05, b_front - 0.05))
        rear = (x_low, x_high, top, (0.36, 0.36, 0.93, 0.865))
        broken = f"{FRONT_DOOR}L" if side == "L" else "Door_RR"
        for role, hinge_y, ys, window, mirrored in (
                (f"{FRONT_DOOR}{side}", F_DOOR, (F_DOOR, b_front), front, True),
                (f"Door_R{side}", R_DOOR, (R_DOOR, 0.896), rear, False)):
            colour = TRIM if role == "Door_RR" else self.body
            z_low = 0.235 + (SAG if role == f"{FRONT_DOOR}L" else 0.0)
            door(p, role, s, colour, (s * (hw - DOOR_R), hinge_y, 0.63), [(ys[0], z_low), (ys[1], z_low)], belt,
                 None if role == broken else window,
                 mirror_at=(self.body, hw - 0.01, -0.74, 0.995) if mirrored and s < 0 else None, extra=self.dents(role))
            if role == broken:
                window_jambs(p, s, window, belt)                     # the body's returns stay when the glass has gone
                with p.part(role):
                    self.broken_window(s, window)

    def broken_window(self, s, window):
        x_low, x_high, top, (fl, fh, bh, bl) = window
        sill = self.belt[2][1]
        quad = [(s * x_low, fl, sill), (s * x_high, fh, top), (s * x_high, bh, top), (s * x_low, bl, sill)]
        for a, b in zip(quad, quad[1:] + quad[:1]):
            _rod(self.p, BLK, a, b, 0.045)
        self.shards([(x - s * 0.006, y, z) for x, y, z in quad], (0.3, 0.25, 0.4, 0.55), (s, 0, 0))

    def dents(self, role):
        """Scrapes down to the primer: jagged patches just proud of a door."""
        def paint(p, s, x_out, y0, y1):
            if role == "Door_RR":
                return
            y, z = y0 + (y1 - y0) * 0.55, 0.52
            scratch, primer = ([(y + 0.9 * a, z + b) for a, b in pts] for pts in (
                ((-0.25, 0.0), (-0.05, 0.09), (0.22, 0.05), (0.12, -0.02), (0.26, -0.10), (-0.08, -0.05)),
                ((-0.14, 0.01), (0.02, 0.05), (0.13, 0.02), (-0.02, -0.02))))
            inlay(p, s, abs(x_out), (scratch, [(DARK, scratch, [primer]), (TRIM, primer, [])]))
        return paint


def wreck(name="GV_Sedan_Damaged_01"):
    return Wreck(name).build()


MODELS = {"GV_Sedan_Damaged_01": wreck}
