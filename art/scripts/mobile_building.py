"""A mobile home: house_building.House on two steel beams and piers over a crawl space, closed by a skirt (docs/assets/briefs/trailer-park.md).

Plan coordinates, the floor's top at FLOOR. What the plan has on top of a house's:
  roof        {"kind": "gable", "ridge": "x", "slope", "over"} as a house's, on a thinner slab
              {"kind": "bow", "rise", "over"}: one shallow arch across the depth
              {"kind": "raised", "over", "middle": (x0, x1, y0, y1)}: nearly flat, the middle part raised with a row of lights on both long sides
  halves      the middles of the chassis along y (two for a double-wide)
  skirt_panel x of the loose panel in the back skirt
  vents       {side: [u]} of the grilles in the skirt
  steps       "wood" or "metal": the flights under the doors of porch_steps and off a deck
  siding      "ribs" or "laps", left out for a house's clapboards
  windows     what a window without a flag is: "slider", left out for a sash window; a window's flag may be "louver"
  doors       "metal": the outside leaves; left out for a house's front door
  plain_doors [side] of the outside doors with a flat frame and no cap (all of them with metal doors)
  paneled     True: grooves in the inside walls
  lamps       [(side, u)] of the porch lamps
  ac          (side, u) of the window with the air conditioner
  meter       (side, u) of the meter box
  awning      (side, u) of the small awning over a door
  patio       (x0, x1) of the long awning along the front
  wheels      x of the first of two axles; the drawbar is at the other end
  rust        {side: [(u, length)]} of the streaks under the roof rail
  seam        True: the joint of the two halves on the end walls

Parts under the floor (size in m, what each sits on):
  rim         0.20 x 0.25, round the floor's edge under the outer walls, FLOOR - 0.25 to FLOOR; carries the walls
  floor slab  0.25 thick, inside the rim
  beams       0.10 x 0.15 along x, 1.22 each side of a half's middle, up to the floor's underside, on the piers
  piers       0.40 x 0.40, from the ground to the beams, about 2.5 apart
The rest is listed in mobile_ground.py, mobile_walls.py and mobile_fittings.py.
"""

import big_parts as bp
import common
import house_building as hb
import house_caps as hc
import house_parts as hp
import house_porch as hpo
import house_roof as hr
import mobile_fittings as mf
import mobile_ground as mg
import mobile_walls as mw
import props_lib
from house_plan import BATH_LEAF, FRONT_LEAF, K_GROUND, K_ROOF, PANEL, plan, style

FLOOR = 0.95
CEILING = 2.5
DECK = 0.1                   # the ceiling slab
SLAB = 0.25                  # the floor slab
ROOF_T = 0.12                # a gable roof's slab
ARCH_T = 0.06                # an arched roof's
CHASSIS = 1.22               # a beam from its half's middle
BEAM = (0.05, 0.15)          # half its width, its height
PIER = 0.2                   # half a pier
PIER_SPACE = 2.5
WALL_T = 0.08                # a wall of the raised middle
RAISED_TOP = 0.46            # its walls' top over the ceiling slab
LIGHTS = (0.2, 0.4)          # the sill and head of its row of lights
BOW, RAISED, GABLE = "bow", "raised", "gable"
K_HALVES, K_SEAM, K_MIDDLE, K_PORCH, K_DOORS, K_STEPS = "halves", "seam", "middle", "porch", "doors", "steps"
ROOF, TRIM, WALL = "roof", "trim", "wall"
K_OVER, K_CEILING, METAL, WOOD_STEPS = "over", "ceiling", "metal", "wood"


def mobile(size, floor, roof, **more):
    """A mobile home's plan: one storey with its lower ceiling and its wider doors."""
    every = {
        K_CEILING: CEILING,
        "inside_doors": {PANEL: (1.06, 2.2), BATH_LEAF: (1.06, 2.2), FRONT_LEAF: (1.28, 2.22)},
        K_HALVES: [size[1] / 2],
        K_STEPS: WOOD_STEPS,
    }
    every.update(more)
    return plan(size, FLOOR, {K_GROUND: floor}, [K_GROUND], roof, **every)


def mobile_style(colours, inside="linen"):
    """A mobile home's style: a house's, with the colours of what only a mobile home has. A role (what a paint may change) has a swatch of
    its own; the woodwork round the doors goes with the room doors."""
    every = {
        "plinth": colours[WALL], "rim": colours.get("plinth", colours[WALL]), "stone": colours["step"], "deck": colours["step"],
        "post": colours[TRIM], "skirt": "fabric_grey", "frame": "wood_light",
        # what no paint changes
        "pier": "concrete", "chassis": "metal_dark", "pipe": "metal_dark", "vent": "metal_dark", "ac": "enamel_white", "meter": "office_dark",
        "tyre": "rubber", "hub": "metal_galv", "iron": "black",
    }
    return style(FLOOR, dict(every, **colours), inside=inside)


def _clip(profile, y0, y1):
    """The part of a roof's profile [(y, height)] from y0 to y1."""
    def height(y):
        for (a, low), (b, high) in zip(profile, profile[1:]):
            if y <= b:
                return low + (high - low) * (y - a) / (b - a)
        return profile[-1][1]

    return [(y0, height(y0)), *[p for p in profile if y0 + 1e-6 < p[0] < y1 - 1e-6], (y1, height(y1))]


class MobileHome(hb.House):
    def __init__(self, name, home_plan, home_style):
        super().__init__(name, home_plan, home_style)
        self.rise = self.ceiling + DECK
        spec = home_plan[K_ROOF]
        if self.kind == GABLE:
            shape = {"eave": 2 * hb.HALF * spec[hc.K_SLOPE], hc.K_SLOPE: spec[hc.K_SLOPE], "flat": 2.4, "thick": ROOF_T, K_OVER: spec[K_OVER], "low": 0.0}
            self.gable = hr.Roof(shape, self.floor_z(self.n), self.width, self.depth)

    # ----- doors and windows -----------------------------------------------------------------------------------------
    def openings_on(self, side):
        return self._openings(0, side)

    def _metal(self):
        return self.plan.get(K_DOORS) == METAL

    def _hinged(self, body, k, leaf, loc, stem, pivot_z):
        if leaf != FRONT_LEAF:
            leaf = "hollow"
        elif self._metal():
            leaf = METAL
        super()._hinged(body, k, leaf, loc, stem, pivot_z)

    def _glazing(self, kind):
        kind = kind or self.plan.get("windows")
        return {"slider": mf.slider, "louver": mf.louver}.get(kind) or super()._glazing(kind)

    def _plain(self, side):
        return self._metal() or side in self.plan.get("plain_doors", [])

    def _outer_trim(self, body, loc, opening, half, height):
        side = hb.K_FRONT if loc.dv[1] < 0 else hb.K_BACK
        if self._plain(side):
            mf.plain_frame(body, loc, half, height, self.colours[TRIM])
        else:
            super()._outer_trim(body, loc, opening, half, height)

    def holes(self, side):
        """[(u0, u1, z0, z1)] that a face's openings and their trim take."""
        floor, out = self.plan[K_GROUND], []
        for o in self._openings(0, side):
            if o[0] == hb.K_WINDOW:
                out += self._bare_round(o, floor)
                continue
            half = self._door_half(o) + (mf.PLAIN if self._plain(side) else 0.14)
            head = self.leaf_size(o[1])[1] + bp.HEAD_GAP + bp.LINING + (mf.PLAIN if self._plain(side) else 0.22)
            out.append((o[2] - half, o[2] + half, floor - 0.001, floor + head))
        return out

    # ----- the storey ------------------------------------------------------------------------------------------------
    def ground_slab_foot(self):
        return self.plan[K_GROUND] - SLAB

    def storey(self, k):
        super().storey(k)
        body, floor = self.fit[k], self.plan[K_GROUND]
        top = self.floor_z(k) + self.ceiling
        mw.storey(self, body, top)
        self._lamps(body)
        self._conditioner(body)
        if "meter" in self.plan:
            side, u = self.plan["meter"]
            mf.meter(body, self.face(side), u, (floor + 0.4, top), self.colours)
        if self.plan.get(K_SEAM):
            self._seam(body, (floor - SLAB, self.floor_z(k + 1)))

    def _seam(self, body, z):
        middle = self.depth / 2
        for side in (hb.K_WEST, hb.K_EAST):
            self.face(side).box(body, (middle - 0.03, middle + 0.03), (-hb.SINK, 0.032), z, self.colours[TRIM])

    def _lamps(self, body):
        """The porch lamps, each with its light and a switch."""
        for side, u in self.plan["lamps"]:
            x, y, z = mf.coach_lamp(body, self.face(side), (u, self.plan[K_GROUND] + 1.9), self.colours)
            where, name = (x - self.width / 2, y - self.depth / 2, z), f"Porch{side.title()}"
            self.emit("light", name, pos=where, colour="warm", range=4.0, intensity=1.0, flicker=False, when="on", shape="point")
            self.emit("switch", name, pos=where, controls=[name], action="toggle", by=["human", "alien"])

    def _conditioner(self, body):
        side, u = self.plan["ac"]
        opening = next(o for o in self._openings(0, side) if o[0] == hb.K_WINDOW and abs(o[1] - u) < 1e-6)
        loc = self._window_loc(side, opening, self.plan[K_GROUND])
        mf.conditioner(body, loc, opening[2], self.style[hb.K_WINDOW][hb.K_DEPTH], self.colours)

    # ----- under the floor -------------------------------------------------------------------------------------------
    def _footing(self, top):
        self._rim(top)
        self._chassis(top - SLAB)
        mg.skirt(self, top - SLAB, self.plan["skirt_panel"])

    def _rim(self, top):
        x, y = (-hb.HALF, self.width + hb.HALF), (-hb.HALF, self.depth + hb.HALF)
        inner = (hb.HALF, self.depth - hb.HALF)
        for xs, ys in ((x, (y[0], hb.HALF)), (x, (inner[1], y[1])), ((x[0], hb.HALF), inner), ((self.width - hb.HALF, x[1]), inner)):
            self.root.box(xs, ys, (top - SLAB, top), self.colours["rim"])

    def _chassis(self, under):
        half, high = BEAM
        foot = under - high
        count = max(1, round((self.width - 1.0) / PIER_SPACE))
        for y in (middle + side * CHASSIS for middle in self.plan[K_HALVES] for side in (-1, 1)):
            self.root.box((0.05, self.width - 0.05), (y - half, y + half), (foot, under + 0.001), self.colours["chassis"])
            for i in range(count + 1):
                x = 0.5 + i * (self.width - 1.0) / count
                self.root.box((x - PIER, x + PIER), (y - PIER, y + PIER), (-0.02, foot + 0.001), self.colours["pier"])
        if "wheels" in self.plan:
            mg.wheels(self, foot, self.plan["wheels"])
            mg.hitch(self, foot)

    def _porch_and_steps(self, top):
        porch, kind = self.plan.get(K_PORCH), self.plan[K_STEPS]
        if porch:
            hpo.deck_and_posts(self.root, porch, top, self.colours)
            u = porch[K_STEPS][0]
            loc = bp.Local((u, -hpo.OUT - porch["depth"]), (1, 0), (0, -1), top)
            mg.Steps(self, loc, WOOD_STEPS, 0.0).build(rails=False)
        for side, u in self.plan["porch_steps"]:
            face = self.face(side)
            loc = bp.Local(face.point(u, 0.0), face.du, face.dv, top)
            mg.Steps(self, loc, kind, mg.LANDING).build(rails=True)

    # ----- the roof --------------------------------------------------------------------------------------------------
    def roof(self):
        body, floor = self.levels[self.n], self.plan[K_GROUND]
        porch = self.plan.get(K_PORCH)
        if porch and porch["roof"]:
            hpo.roof(body, porch, floor, self.colours)
        self._cap()
        if "awning" in self.plan:
            side, u = self.plan["awning"]
            mf.door_awning(body, self.face(side), u, floor, self.colours)
        if "patio" in self.plan:
            mf.patio_awning(body, self.root, self.face(hb.K_FRONT), self.plan["patio"], self.colours)
        if self.plan.get(K_SEAM):
            self._seam(body, (self.floor_z(self.n), self.gable.under(self.depth / 2) - 0.14))

    def floors(self, k):
        if k == self.n and self.kind == RAISED:
            self._open_ceiling()
            return
        super().floors(k)

    def _cap(self):
        if self.kind == GABLE:
            super()._cap()
            return
        body, z = self.levels[self.n], self.floor_z(self.n)
        self.floors(self.n)
        self.band(self.n)
        for side in (hb.K_FRONT, hb.K_BACK):
            self.face(side).box(body, (-hb.HALF, self.width + hb.HALF), (-hb.SINK, 0.03), (z - 0.1, z - 0.035), self.colours[TRIM])
        profile = self._bow(body, z) if self.kind == BOW else self._raised(body, z)
        mw.band(self, body, z - DECK, lambda y: z + _clip(profile, y, y + 0.001)[0][1])

    def _arch(self, body, profile, x, z):
        """A piece of an arched roof over x = (x0, x1), its underside the profile over z."""
        outline = [(y, z + h) for y, h in profile] + [(y, z + h + ARCH_T) for y, h in profile[::-1]]
        hp.prism_x(body, outline, x, lambda normal: self.colours[ROOF] if normal[2] > 0.3 else self.colours[TRIM])

    def _arch_ends(self, body, profile, z):
        """The end walls up to an arched roof and the rails round its edges."""
        under = _clip(profile, -hb.HALF, self.depth + hb.HALF)
        for x in ((-hb.HALF, hb.HALF), (self.width - hb.HALF, self.width + hb.HALF)):
            outline = [(-hb.HALF, z - 0.02), (self.depth + hb.HALF, z - 0.02), *[(y, z + h + 0.005) for y, h in under[::-1]]]
            hp.prism_x(body, outline, x, self.colours[WALL])
        over = self.plan[K_ROOF][K_OVER]
        ends = (-hb.HALF - over, self.width + hb.HALF + over)
        lift = z + ARCH_T / 2
        for y, h in (profile[0], profile[-1]):
            hc.bar(body, (ends[0], y, lift + h), (ends[1], y, lift + h), self.colours[TRIM], 0.09)
        for x in ends:
            for (y0, h0), (y1, h1) in zip(profile, profile[1:]):
                hc.bar(body, (x, y0, lift + h0), (x, y1, lift + h1), self.colours[TRIM], 0.08)

    def _bow(self, body, z):
        spec = self.plan[K_ROOF]
        over, rise = spec[K_OVER], spec["rise"]
        middle, half = self.depth / 2, self.depth / 2 + hb.HALF
        reach = half + over
        profile = []
        for i in range(9):
            y = middle - reach + reach * i / 4
            profile.append((y, -0.01 + rise * (1 - ((y - middle) / half) ** 2)))
        self._arch(body, profile, (-hb.HALF - over, self.width + hb.HALF + over), z)
        self._arch_ends(body, profile, z)
        return profile

    def _open_ceiling(self):
        """The ceiling slab of a raised roof, open under its middle."""
        z = self.floor_z(self.n)
        hx0, hx1, hy0, hy1 = self.plan[K_ROOF][K_MIDDLE]
        y = (hb.HALF, self.depth - hb.HALF)
        def paint(normal, _centre):
            return self.colours[ROOF if normal[2] > 0.5 else K_CEILING]

        for xs, ys in (((hb.HALF, hx0), y), ((hx1, self.width - hb.HALF), y), ((hx0, hx1), (y[0], hy0)), ((hx0, hx1), (hy1, y[1]))):
            self.levels[self.n].box(xs, ys, (z - DECK, z), paint)

    def _raised(self, body, z):
        spec = self.plan[K_ROOF]
        over, middle = spec[K_OVER], self.depth / 2
        front = [(-hb.HALF - over, -0.045), (-hb.HALF, -0.01), (0.25, 0.06), (0.9, 0.095)]
        profile = [*front, (middle, 0.11), *[(self.depth - y, h) for y, h in front[::-1]]]
        hx0, hx1, hy0, hy1 = spec[K_MIDDLE]
        cut = (hx0 - WALL_T / 2, hx1 + WALL_T / 2)
        self._arch(body, profile, (-hb.HALF - over, cut[0]), z)
        self._arch(body, profile, (cut[1], self.width + hb.HALF + over), z)
        for y0, y1 in ((profile[0][0], hy0 - WALL_T / 2), (hy1 + WALL_T / 2, profile[-1][0])):
            self._arch(body, _clip(profile, y0, y1), cut, z)
        self._arch_ends(body, profile, z)
        self._middle(body, z, spec[K_MIDDLE])
        return profile

    def _middle(self, body, z, rect):
        """The raised middle: two plain ends, two long walls with lights and its own roof."""
        hx0, hx1, hy0, hy1 = rect
        inside = self.style["inside"]["room"]
        for x, way in (((hx0 - WALL_T, hx0), 1), ((hx1, hx1 + WALL_T), -1)):
            body.box(x, (hy0, hy1), (z, z + RAISED_TOP),
                     lambda normal, _c, way=way: inside if normal[0] * way > 0.5 else self.colours[WALL])
        for y, way in (((hy0 - WALL_T, hy0), 1), ((hy1, hy1 + WALL_T), -1)):
            self._light_wall(body, (hx0 - WALL_T, hx1 + WALL_T), (y, way), z)
        edge = WALL_T + 0.08
        def paint(normal, _centre):
            if normal[2] > 0.5:
                return self.colours[ROOF]
            return self.colours[K_CEILING if normal[2] < -0.5 else TRIM]

        body.box((hx0 - edge, hx1 + edge), (hy0 - edge, hy1 + edge), (z + RAISED_TOP, z + RAISED_TOP + ARCH_T), paint)

    def _light_wall(self, body, x, wall, z):
        """A long wall of the raised middle with its row of see-through lights: wall = ((y0, y1), the way into the room)."""
        (y, way), (sill, head) = wall, LIGHTS
        inside = self.style["inside"]["room"]

        def paint(normal, _centre):
            return inside if normal[1] * way > 0.5 else self.colours[WALL]

        body.box(x, y, (z, z + sill), paint)
        body.box(x, y, (z + head, z + RAISED_TOP), paint)
        count = max(2, int((x[1] - x[0]) / 0.9))
        post = 0.18
        pane = (x[1] - x[0] - post * (count + 1)) / count
        for i in range(count + 1):
            a = x[0] + i * (pane + post)
            body.box((a, a + post), y, (z + sill, z + head), paint)
        for i in range(count):
            a = x[0] + post + i * (pane + post)
            mid = sum(y) / 2
            body.box((a - 0.01, a + pane + 0.01), (mid - 0.004, mid + 0.004), (z + sill - 0.01, z + head + 0.01), self.colours["glass"])

    # ----- building it ------------------------------------------------------------------------------------------------
    def build(self):
        super().build()
        if not self.plan.get("paneled"):
            return
        for soup in {id(s): s for s in (*self.fit, *self.levels)}.values():
            mw.groove(soup, self.style["inside"]["room"], self.colours["groove"])

    def finish(self, collection_name=None):
        root, coll = super().finish(collection_name)
        self.trait("power")
        reg = props_lib.INTERACTIONS[self.name]
        reg["traits"] = sorted(self.traits)
        self._place_emitters(root, coll, common.name_prefix(), reg)
        return root, coll
