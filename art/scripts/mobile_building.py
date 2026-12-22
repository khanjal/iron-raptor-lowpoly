"""A mobile home: house_building.House on two steel beams and piers over a crawl space, closed by a skirt (docs/assets/briefs/trailer-park.md).

Plan coordinates, the floor's top at FLOOR. What the plan has on top of a house's:
  roof        {"kind": "gable", "ridge": "x", "slope", "over"} as a house's, on a thinner slab
              {"kind": "bow", "rise", "over"}: one shallow arch across the depth
              {"kind": "raised", "over", "middle": (x0, x1, y0, y1)}: nearly flat, the middle part raised with a row of lights on both long sides
  skirt_panel x of the loose panel in the back skirt
  halves      the middles of the chassis along y (two for a double-wide)
  seam        True: the joint of the two halves on the end walls

Parts (size in m, place, what each sits on):
  rim         0.20 x 0.25, round the floor's edge under the outer walls, FLOOR - 0.25 to FLOOR; carries the walls
  floor slab  0.25 thick, inside the rim
  beams       0.10 x 0.15 along x, 1.22 each side of a half's middle, up to the floor's underside, on the piers
  piers       0.40 x 0.40, from the ground to the beams, about 2.5 apart
  skirt       sheet 0.03, 0.02 in from the wall's face, ground to the rim, with a foot rail, a top rail and ribs every 0.6
  SkirtPanel  1.20 x 0.70 in the back skirt, hinged along its foot, falls outwards
  steps       1.76 wide, a landing at the floor and five risers, against the wall under each outside door without a deck
"""

import big_parts as bp
import house_building as hb
import house_caps as hc
import house_parts as hp
import house_porch as hpo
import house_roof as hr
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
SKIRT = (-0.05, -0.02)       # the sheet, outwards from the wall's face
RAIL = (-0.055, -0.014)
RIB = (-0.022, -0.012)
RIB_SPACE = 0.6
PANEL_W = 1.2
STEP_W = 1.76
WALL_T = 0.08                # a wall of the raised middle
RAISED_TOP = 0.46            # its walls' top over the ceiling slab
LIGHTS = (0.2, 0.4)          # the sill and head of its row of lights
BOW, RAISED, GABLE = "bow", "raised", "gable"
K_HALVES, K_PANEL, K_SEAM, K_MIDDLE, K_PORCH = "halves", "skirt_panel", "seam", "middle", "porch"
ROOF, TRIM, WALL, SKIRTING = "roof", "trim", "wall", "skirt"
K_OVER, K_CEILING = "over", "ceiling"


def mobile(size, floor, roof, **more):
    """A mobile home's plan: one storey with its lower ceiling and its wider doors."""
    every = {
        K_CEILING: CEILING,
        "inside_doors": {PANEL: (0.98, 2.03), BATH_LEAF: (0.98, 2.03), FRONT_LEAF: (1.28, 2.22)},
        K_HALVES: [size[1] / 2],
    }
    every.update(more)
    return plan(size, FLOOR, {K_GROUND: floor}, [K_GROUND], roof, **every)


def mobile_style(colours, inside="linen"):
    """A mobile home's style: a house's, with the colours of what only a mobile home has."""
    every = {
        "plinth": colours[WALL], "rim": colours.get("plinth", colours[WALL]), "stone": "wood_grey", "step": "wood_grey", "post": "wood_light",
        "deck": "wood_light", SKIRTING: "office_grey", "pier": "concrete",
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

    # ----- the storey ------------------------------------------------------------------------------------------------
    def ground_slab_foot(self):
        return self.plan[K_GROUND] - SLAB

    def storey(self, k):
        super().storey(k)
        if not self.plan.get(K_SEAM):
            return
        middle = self.depth / 2
        for side in (hb.K_WEST, hb.K_EAST):
            self.face(side).box(self.fit[k], (middle - 0.03, middle + 0.03), (-hb.SINK, 0.032),
                                (self.plan[K_GROUND] - SLAB, self.floor_z(k + 1)), self.colours[TRIM])

    # ----- under the floor -------------------------------------------------------------------------------------------
    def _footing(self, top):
        self._rim(top)
        self._chassis(top - SLAB)
        self._skirt(top - SLAB)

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
            self.root.box((0.05, self.width - 0.05), (y - half, y + half), (foot, under + 0.001), self.colours["hardware"])
            for i in range(count + 1):
                x = 0.5 + i * (self.width - 1.0) / count
                self.root.box((x - PIER, x + PIER), (y - PIER, y + PIER), (-0.02, foot + 0.001), self.colours["pier"])

    def _skirt(self, under):
        u = self.plan[K_PANEL]
        opening = (u - PANEL_W / 2, u + PANEL_W / 2)
        for side in hb.OUTWARD:
            gaps = [opening] if side == hb.K_BACK else []
            for b, z in ((SKIRT, (-0.01, under + 0.005)), (RAIL, (-0.012, 0.06)), (RAIL, (under - 0.06, under + 0.002))):
                self._skirt_strip(side, b, z, gaps)
            self._ribs(side, under, gaps)
        self._panel(u, under)

    def _skirt_strip(self, side, b, z, gaps):
        """A strip of the skirt along one side; the front's and back's take the corners."""
        end = b[1] if side in (hb.K_FRONT, hb.K_BACK) else b[0]
        for u0, u1 in bp.stretches(-hb.HALF - end, self.length(side) + hb.HALF + end, gaps):
            self.face(side).box(self.root, (u0, u1), b, z, self.colours[SKIRTING])

    def _ribs(self, side, under, gaps):
        count = int(self.length(side) / RIB_SPACE)
        for i in range(count + 1):
            a = i * self.length(side) / count
            if not any(u0 - 0.03 < a < u1 + 0.03 for u0, u1 in gaps):
                self.face(side).box(self.root, (a - 0.015, a + 0.015), RIB, (0.05, under - 0.055), self.colours[SKIRTING])

    def _panel(self, u, under):
        """The loose panel in the back skirt, hinged along its foot."""
        face = self.face(hb.K_BACK)
        half = PANEL_W / 2 - 0.004
        leaf = self.part_soup(self.role("SkirtPanel"), (*face.point(u, RIB[1]), 0.0), "hinge", "x", -90.0, 0)
        face.box(leaf, (u - half, u + half), SKIRT, (0.003, under - 0.003), self.colours[SKIRTING])
        for a in (u - half + 0.02, u, u + half - 0.02):
            face.box(leaf, (a - 0.015, a + 0.015), RIB, (0.03, under - 0.03), self.colours["hardware"])

    def _porch_and_steps(self, top):
        porch = self.plan.get(K_PORCH)
        if porch:
            hpo.deck_and_posts(self.root, porch, top, self.colours)
        for side, u in self.plan["porch_steps"]:
            face = self.face(side)
            loc = bp.Local(face.point(u, 0.0), face.du, face.dv, top)
            hpo.flight(self.root, loc, top, self.colours["step"], self.colours["rail"], STEP_W)

    # ----- the roof --------------------------------------------------------------------------------------------------
    def roof(self):
        porch = self.plan.get(K_PORCH)
        if porch and porch["roof"]:
            hpo.roof(self.levels[self.n], porch, self.plan[K_GROUND], self.colours)
        self._cap()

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
        if self.kind == BOW:
            self._bow(body, z)
        else:
            self._raised(body, z)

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
