"""A walk-through building with a curtain wall instead of punched walls: big_building.Building with its outside replaced. Glass from floor to ceiling in
bays with proud mullions, a dark band over each floor, columns behind the glass, stone round the foot, louvres on a plant storey, a roofed terrace
with a glass guard behind which the glass steps back, and a slanted crown screen above the roof with the frame that holds it.

What it reads:
  style["curtain"]  {"bay": mullion spacing, "column": the columns' side, "columns": [places along each side], "crown": (height at the front, at the
                    back), "paving": how far the paving reaches round the building}
  a floor's keys    "stone": {side: (u0, u1)} stretches of that side that are stone instead of glass, "clear_band": {side: (u0, u1)} where the band
                    under the floor is clear glass (a room open into the storey below), "open_sides": {side: (u0, u1)} no glass, no corner posts (a
                    terrace), "louvres": True, "screens": [(axis, line, u0, u1, openings)] inner glass walls (the back of a terrace)
  plan["glass_guards"]  {level: [((x, y), (x, y))]}
Openings in a curtain side are those of big_building; a door's frame stands in the glass. Everything that belongs to storey k (glass, mullions, the
band under its floor) goes into its walls, so that alike storeys share one mesh.
"""

import math

import big_facade as bf
import big_parts as bp
from big_building import ALONG, CEILING, OUTER, Building, at, u_of

K_GLASS, K_FRAME, K_SPANDREL, K_COLUMN = "glass", "frame", "spandrel", "column"
REVOLVING, DOCK = "revolving", "dock"
GLASS_B = (-0.15, -0.138)          # the pane, out from the outside wall's centre line: its inner face is where the floors and inside walls end
MULLION_B = (-0.2, -0.035)         # 0.1 m proud of the glass, 5 cm behind it
RAIL_B = (-0.17, -0.11)
BAND_B = (-0.15, -0.09)
MULLION = 0.035                    # half a mullion's width
EDGE = 0.15                        # floor edge from the centre line
UNDER = 0.004                      # a column stops this far under the walls' tops, so the two never share a face
SIDE_NAMES = ("front", "back", "west", "east")


def quad(solids, points, normal, colour):
    """One face through `points`, turned to face along `normal`."""
    a, b, c = points[0], points[1], points[2]
    n = ((b[1] - a[1]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[1] - a[1]),
         (b[2] - a[2]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[2] - a[2]),
         (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]))
    if sum(n[k] * normal[k] for k in range(3)) < 0:
        points = points[::-1]
    base = solids._verts(points)
    solids._face(range(base, base + len(points)), colour)


def mullion(solids, loc, u, z0, z1, colour, slope=(0.0, 0.0), cap=False):
    """An upright from z0 to z1 without ends nobody sees: eight triangles, and two more with `cap`, for a top that shows in a cut view.
    slope: how much higher than z1 its two sides end."""
    dv, du = (loc.dv[0], loc.dv[1], 0.0), (loc.du[0], loc.du[1], 0.0)

    def p(a, b, top):
        return (*loc.point(u + a * MULLION, b), loc.floor + (z1 + slope[(a + 1) // 2] if top else z0))

    near, far = MULLION_B
    for a, b, normal in (((-1, 1), (far, far), dv), ((1, -1), (near, near), tuple(-v for v in dv))):
        quad(solids, [p(a[0], b[0], False), p(a[1], b[1], False), p(a[1], b[1], True), p(a[0], b[0], True)], normal, colour)
    for a, way in ((-1, -1), (1, 1)):
        quad(solids, [p(a, near, False), p(a, far, False), p(a, far, True), p(a, near, True)], tuple(way * v for v in du), colour)
    if cap:
        quad(solids, [p(-1, near, True), p(1, near, True), p(1, far, True), p(-1, far, True)], (0, 0, 1), colour)


class CurtainBuilding(Building):
    """A Building whose outline is glass. The plan and style are Building's with the keys above."""

    def side_length(self, side):
        return self.width if side in ("front", "back") else self.depth

    def side_loc(self, side):
        """Local axes of a side of the bounding box: a is the plan coordinate along it, b outwards from its centre line."""
        axis, line, out = {"front": ("x", 0.0, -1), "back": ("x", self.depth, 1), "west": ("y", 0.0, -1), "east": ("y", self.width, 1)}[side]
        return bp.Local(at(axis, line, 0.0), ALONG[axis][0], (0, out) if axis == "x" else (out, 0))

    def _marks(self, length):
        """Where the mullions stand along a side, the corners apart."""
        bay = self.style["curtain"]["bay"]
        n = round(length / bay)
        return [length * i / n for i in range(1, n)]

    @staticmethod
    def _cut(span, gaps):
        return [s for s in bp.stretches(span[0], span[1], gaps) if s[1] - s[0] > 1e-3]

    # ----- one side of one storey ---------------------------------------------------------------------------------------
    def _span(self, side):
        """What of a side the glass covers: the sides along x run over the corners' inner edges, those along y stop short of them."""
        length = self.side_length(side)
        return (EDGE, length - EDGE) if side in ("front", "back") else (-GLASS_B[1], length + GLASS_B[1])

    def _glass(self, solids, loc, span, z, holes):
        for u0, u1, z0, z1 in self._pieces(span, z, holes):
            if u1 - u0 > 1e-3 and z1 - z0 > 1e-3:
                loc.box(solids, (u0, u1), GLASS_B, (z0, z1), self.colours[K_GLASS])

    def _rails(self, solids, loc, span, z, holes):
        """The rail on the floor and the one under the ceiling."""
        top = z[1] - 3 * UNDER                              # under the mullions' tops, which are under the columns' and the walls'
        for low, high in ((z[0], z[0] + 0.06), (top - 0.06, top)):
            gaps = [(h[0], h[1]) for h in holes if h[2] < high and h[3] > low]
            for a, b in self._cut(span, gaps):
                loc.box(solids, (a, b), RAIL_B, (low, high), self.colours[K_FRAME])

    def _mullions(self, solids, loc, places, z, holes, low):
        """A mullion at every place from `low` (the band below) to the ceiling, standing on the head of an opening it crosses."""
        top = z[1] - 2 * UNDER
        for u in places:
            crossed = [h for h in holes if h[0] - MULLION < u < h[1] + MULLION]
            over = [h[3] for h in crossed]
            if not over:
                mullion(solids, loc, u, low, top, self.colours[K_FRAME], cap=True)
                continue
            if low < z[0] - 1e-3 and min(h[2] for h in crossed) > z[0] - 1e-3:
                mullion(solids, loc, u, low, z[0], self.colours[K_FRAME])
            if max(over) < z[1] - 0.05:
                mullion(solids, loc, u, max(over), top, self.colours[K_FRAME], cap=True)

    def _curtain_side(self, k, floor, side):
        """Glass, rails and mullions of one side of storey k."""
        solids, z0 = self.fit[k], self.floor_z(k)
        loc = self.side_loc(side)
        z = (z0, z0 + self.ceiling)
        stone = floor.get("stone", {}).get(side)
        opened = floor.get("open_sides", {}).get(side)
        seg = next(s for s in self.outline(k) if self.side(s) == side)
        openings = self.openings(k, seg)
        skip = [stone] if stone else []
        skip += [opened] if opened else []
        low = z0 - (self.rise - self.ceiling) if k else z0
        on_stone = self._on_stone(k, floor, side)
        for a, b in self._cut(self._span(side), skip):
            holes = [self._hole(o, z0) for o in openings if a < u_of(o) < b] + [h for h in on_stone if a < h[0] < b]
            places = [u for u in self._marks(self.side_length(side)) if a - 1e-3 <= u <= b + 1e-3]
            self._infill(k, floor, side, (a, b), holes)
            self._mullions(solids, loc, places, z, holes, low)
            for o in openings:
                if a < u_of(o) < b:
                    self._curtain_opening(k, seg, o)
        if opened and k:                                      # over an open side the slab's edge still has its mullions
            for u in (u for u in self._marks(self.side_length(side)) if opened[0] - 1e-3 <= u < opened[1] - 1e-3):
                mullion(solids, loc, u, low, z0, self.colours[K_FRAME])

    def _infill(self, k, floor, side, span, holes):
        """What fills a stretch of storey k's side between the mullions: louvres, or glass and its rails."""
        solids, loc = self.fit[k], self.side_loc(side)
        z = (self.floor_z(k), self.floor_z(k) + self.ceiling)
        if floor.get("louvres"):
            self._louvres(solids, loc, span, z)
            return
        self._glass(solids, loc, span, z, holes)
        end = -RAIL_B[0] if side in ("west", "east") else EDGE                  # the rails along x run through the corners
        self._rails(solids, loc, (max(span[0], end), min(span[1], self.side_length(side) - end)), z, holes)

    def _louvres(self, solids, loc, span, z):
        """Slats that fall outwards, in front of the mullions' backs."""
        step = 0.23
        h = z[0] + 0.05
        while h + 0.16 < z[1]:
            profile = [(-0.15, h + 0.1), (-0.065, h), (-0.065, h + 0.03), (-0.15, h + 0.13)]
            solids.closed_loft([[loc.at(u, b, height) for b, height in profile] for u in span], self.colours[K_FRAME])
            h += step

    def _band(self, k, floor, side):
        """The dark band over the floor's slab, under storey k's glass."""
        solids, z0 = self.fit[k], self.floor_z(k)
        loc = self.side_loc(side)
        z = (z0 - (self.rise - self.ceiling), z0)
        length = self.side_length(side)
        span = (-BAND_B[1], length + BAND_B[1]) if side in ("front", "back") else (EDGE, length - EDGE)
        stone = floor.get("stone_band", {}).get(side)
        clear = floor.get("clear_band", {}).get(side)
        if stone:
            self._stone_band(k, side, stone, z)
        for a, b in self._cut(span, [c for c in (stone, clear) if c]):
            loc.box(solids, (a, b), BAND_B, z, self.colours[K_SPANDREL])
        if clear:
            loc.box(solids, (max(span[0], clear[0]), min(span[1], clear[1])), GLASS_B, z, self.colours[K_GLASS])

    def _stone_band(self, k, side, span, z):
        seg = next(s for s in self.outline(k) if self.side(s) == side)
        house = self.style["curtain"].get("dock") if side == self._dock_side() else None
        for a, b in self._cut(self._stone_ends(seg, span), [house[0]] if house else []):
            self._wall(self.fit[k], k, (seg.axis, seg.line, self.outer_thickness), (a, b), z, [], dado=False, out=seg.out)

    def _stone_ends(self, seg, span):
        """A stone stretch as far as it goes: walls along x run over the corners, walls along y stop at their faces."""
        over = -self.outer_thickness / 2 if seg.axis == "x" else self.outer_thickness / 2
        length = self.width if seg.axis == "x" else self.depth
        return max(span[0], over), min(span[1], length - over)

    def _corner(self, solids, corner, z, cap=False):
        """The square post where two sides' glass meets: corner = (on the east, on the back)."""
        near, far = -MULLION_B[1], -MULLION_B[0]
        x = (self.width - far, self.width - near) if corner[0] else (near, far)
        y = (self.depth - far, self.depth - near) if corner[1] else (near, far)
        for axis, value, way, other in (("x", x[0], -1, y), ("x", x[1], 1, y), ("y", y[0], -1, x), ("y", y[1], 1, x)):
            points = [(value, other[0], z[0]), (value, other[1], z[0]), (value, other[1], z[1]), (value, other[0], z[1])]
            normal = (way, 0, 0)
            if axis == "y":
                points = [(p[1], p[0], p[2]) for p in points]
                normal = (0, way, 0)
            quad(solids, points, normal, self.colours[K_FRAME])
        if cap:
            quad(solids, [(x[0], y[0], z[1]), (x[1], y[0], z[1]), (x[1], y[1], z[1]), (x[0], y[1], z[1])], (0, 0, 1), self.colours[K_FRAME])

    def _corners(self, k, floor):
        z0 = self.floor_z(k)
        low = z0 - (self.rise - self.ceiling) if k else z0
        opened = floor.get("open_sides", {})
        for corner in ((False, False), (True, False), (False, True), (True, True)):
            here = "back" if corner[1] else "front"
            top = z0 if here in opened else z0 + self.ceiling - 2 * UNDER
            if top > low + 1e-3:
                self._corner(self.fit[k], corner, (low - 2 * UNDER if k else low, top), cap=here not in opened)

    def _columns(self, k):
        """The square columns behind the glass, from the floor below's ceiling to this one's."""
        spec = self.style["curtain"]
        z0 = self.floor_z(k)
        low = z0 - (self.rise - self.ceiling) if k else z0
        size, half = spec["column"], spec["column"] / 2
        near, far = EDGE, self.width - EDGE
        places = [(x, y) for x in (near + half, far - half) for y in (near + half, far - half)]
        places += [(u, y) for u in spec["columns"] for y in (near + half, self.depth - EDGE - half)]
        places += [(x, u) for u in spec["columns"] for x in (near + half, far - half)]
        for x, y in places:
            up = (low - UNDER if k else low, z0 + self.ceiling - UNDER)
            self.fit[k].box((x - size / 2, x + size / 2), (y - size / 2, y + size / 2), up, self.colours[K_COLUMN])

    # ----- stone and screens ------------------------------------------------------------------------------------------------
    def _stone_side(self, k, floor, side, seg):
        """The stone stretch of a side: a wall like any outside wall, with its doors and windows, and its band under the floor above."""
        span = floor["stone"][side]
        z0 = self.floor_z(k)
        run = (seg.axis, seg.line, self.outer_thickness)
        openings = [o for o in self.openings(k, seg) if span[0] < u_of(o) < span[1]]
        ends = self._stone_ends(seg, span)
        house = self.style["curtain"].get("dock") if side == self._dock_side() else None
        for a, b in self._cut(ends, [house[0]] if house else []):
            own = [self._hole(o, z0) for o in openings if a < u_of(o) < b]
            if not k:                                          # the stone goes down to the ground, so a door has a sill
                self._wall(self.fit[k], k, run, (a, b), (0.0, z0 - UNDER / 2), [], dado=False, out=seg.out)
            self._wall(self.fit[k], k, run, (a, b), (z0, z0 + self.ceiling), own, out=seg.out)
        if house and not k:
            self._housing(side, k, (0.0, z0 + self.ceiling))
        for o in openings:
            self._opening(k, run, o, seg)

    def _dock_side(self):
        """The side with the dock's door on storey 1, if the style gives its housing."""
        for side, openings in self.plan["floors"][self.plan["storeys"][0]]["outer"].items():
            if any(o[0] == DOCK for o in openings):
                return side
        return None

    def _dock_opening(self):
        return next(o for o in self.plan["floors"][self.plan["storeys"][0]]["outer"][self._dock_side()] if o[0] == DOCK)

    def _housing(self, side, k, rows):
        """The stone over and beside the dock's door, up into storey 2: style["curtain"]["dock"] = ((u0, u1) along the side, the top of the stone over
        storey 1's floor). rows = the heights of it that storey k holds."""
        (u0, u1), top = self.style["curtain"]["dock"]
        _, u, width, height = self._dock_opening()
        loc, base = self.side_loc(side), self.floor_z(0)
        low, high = rows[0], min(rows[1], base + top)
        if high - low < 1e-3:
            return
        stone, inside = self.colours["wall"], self.style["inside"]["utility"]
        out = loc.dv

        def paint(normal, _centre):
            return inside if normal[0] * out[0] + normal[1] * out[1] < -0.5 else stone

        holes = [(u - width / 2, u + width / 2, base - UNDER / 2, base + height)]   # the sill just under the floor, not in one face with it
        for a0, a1, z0, z1 in self._pieces((u0, u1), (low, high), holes):
            if a1 - a0 > 1e-3 and z1 - z0 > 1e-3:
                loc.box(self.fit[k], (a0, a1), (-self.outer_thickness / 2, self.outer_thickness / 2), (z0 - loc.floor, z1 - loc.floor), paint)

    def _on_stone(self, k, floor, side):
        """The hole in storey 2's glass where the dock's housing stands, with a rail on top of it."""
        if k != 1 or "stone_band" not in floor or side != self._dock_side() or "dock" not in self.style["curtain"]:
            return []
        (u0, u1), top = self.style["curtain"]["dock"]
        z = self.floor_z(0) + top
        self.side_loc(side).box(self.fit[k], (u0, u1), RAIL_B, (z, z + 0.06), self.colours[K_FRAME])
        self._housing(side, k, (self.floor_z(0) + self.ceiling, self.floor_z(k) + self.ceiling))
        return [(u0, u1, self.floor_z(0), z)]

    def _door_run(self, seg):
        """The doors of a glass wall stand in the glass: its "wall" is the frame's depth."""
        return seg.axis, seg.line - seg.out * -(GLASS_B[0] + GLASS_B[1]) / 2, 0.1

    def _curtain_opening(self, k, seg, opening):
        if opening[0] in (REVOLVING, DOCK):
            self.special(k, seg, opening)
        else:
            self._door(self.fit[k], k, self._door_run(seg), opening, self.floor_z(k))

    def _hole(self, opening, z):
        if opening[0] in (REVOLVING, DOCK):
            _, u, width, height = opening
            return u - width / 2, u + width / 2, z, z + height
        return super()._hole(opening, z)

    def _opening(self, k, run, opening, seg=None):
        if opening[0] in (REVOLVING, DOCK):
            self.special(k, seg, opening)
        else:
            super()._opening(k, run, opening, seg)

    def special(self, k, seg, opening):
        """A revolving or dock door (big_doors)."""

    def _screen(self, k, screen):
        """A glass wall inside the outline, facing `out` of the storey: (axis, line, u0, u1, openings)."""
        axis, line, u0, u1, openings = screen
        z0 = self.floor_z(k)
        z = (z0, z0 + self.ceiling)
        mid = (GLASS_B[0] + GLASS_B[1]) / 2
        loc = bp.Local(at(axis, line, 0.0, mid), ALONG[axis][0], (0, -1) if axis == "x" else (-1, 0))
        holes = [self._hole(o, z0) for o in openings]
        span = (max(u0, -GLASS_B[1]), min(u1, self.width + GLASS_B[1]))
        self._glass(self.fit[k], loc, (max(span[0], EDGE), min(span[1], self.width - EDGE)), z, holes)      # up to the side panes, not into them
        self._rails(self.fit[k], loc, (0.2, self.width - 0.2), z, holes)
        self._mullions(self.fit[k], loc, self._marks(self.width), z, holes, z0)
        for o in openings:
            self._door(self.fit[k], k, (axis, line, 0.1), o, z0)

    # ----- a storey -------------------------------------------------------------------------------------------------------
    def _outer_walls(self, k, height):
        floor = self.plan_of(k)
        for side in SIDE_NAMES:
            seg = next(s for s in self.outline(k) if self.side(s) == side)
            if side in floor.get("stone", {}):
                self._stone_side(k, floor, side, seg)
            self._curtain_side(k, floor, side)
            if k:
                self._band(k, floor, side)
        self._corners(k, floor)
        self._columns(k)
        for screen in floor.get("screens", []):
            self._screen(k, screen)

    def band(self, k):
        """The band between two storeys is glass and stone, which storey k's walls hold; here are the stair's and the shafts' walls through it."""
        z = self.floor_z(k)
        height = (z - (self.rise - self.ceiling), z)
        self.stair_liners(k, height, self.outline(k - 1))
        if k < self.n:
            self.lift_liners(k, height)

    def _door_name(self, k, run, u, way):
        """The doors in the front of the lobby are the main doors."""
        axis, line, _ = run
        if k == 0 and axis == "x" and abs(line) < 0.5:
            return "MainDoorW" if u < self.width / 2 else "MainDoorE"
        return super()._door_name(k, run, u, way)

    # ----- the ground --------------------------------------------------------------------------------------------------------
    def foundation(self):
        """A footing under the floor and paving level with it all round, falling to the ground at 1 in 12."""
        top, stone = self.plan["ground"], self.colours["plinth"]
        reach = self.style["curtain"]["paving"]
        fall = 12 * top
        self.root.box((EDGE, self.width - EDGE), (EDGE, self.depth - EDGE), (-0.3, 0.0), stone)

        def ring(out, z):
            return [(-out, -out, z), (self.width + out, -out, z), (self.width + out, self.depth + out, z), (-out, self.depth + out, z)]

        self.root.closed_loft([ring(reach + fall, 0.0), ring(reach, top), ring(-EDGE, top), ring(-EDGE, 0.0)], stone, loop=True)

    # ----- the crown ------------------------------------------------------------------------------------------------------------
    def crown_height(self, y):
        """The screen's height over the roof deck, y from the front."""
        front, back = self.style["curtain"]["crown"]
        return front + (back - front) * min(max(y, 0.0), self.depth) / self.depth

    def _crown_heights(self, side, a, b):
        if side == "front":
            return self.crown_height(0.0), self.crown_height(0.0)
        if side == "back":
            return self.crown_height(self.depth), self.crown_height(self.depth)
        return self.crown_height(a), self.crown_height(b)

    def _sloped(self, solids, loc, span, b, rows, colour):
        """A solid between two places along a side whose bottom and top may slope: rows = (z at the first place, at the second) for both."""
        low, high = rows
        rings = [[loc.at(u, b[0], low[i]), loc.at(u, b[1], low[i]), loc.at(u, b[1], high[i]), loc.at(u, b[0], high[i])] for i, u in enumerate(span)]
        solids.closed_loft(rings, colour)

    def _crown_side(self, side):
        """Glass, mullions and the top rail of one side of the screen, and behind it the frame that holds it."""
        n, deck = self.n, self.floor_z(self.n)
        solids = self.fit[n]
        loc = self.side_loc(side)
        low = deck - (self.rise - self.ceiling)
        span = self._span(side)
        h0, h1 = self._crown_heights(side, *span)
        self._sloped(solids, loc, span, GLASS_B, ((deck, deck), (deck + h0, deck + h1)), self.colours[K_GLASS])
        rail = self.colours[K_FRAME]
        for u in self._marks(self.side_length(side)):
            a, b = self._crown_heights(side, u - MULLION, u + MULLION)
            mullion(solids, loc, u, low, deck + a, rail, (0.0, b - a))
        self._sloped(solids, loc, span, (MULLION_B[0], MULLION_B[1]), ((deck + h0, deck + h1), (deck + h0 + 0.07, deck + h1 + 0.07)), rail)
        self._frame_behind(side, loc, deck)

    def _frame_behind(self, side, loc, deck):
        """Steel posts behind the screen, a rail half way up it and struts down to the deck."""
        solids, steel = self.levels[self.n], self.colours["rail"]
        length = self.side_length(side)
        along = (0.35, length - 0.35) if side in ("front", "back") else (0.5, length - 0.5)
        mids = [h / 2 for h in self._crown_heights(side, *along)]
        self._sloped(solids, loc, along, (-0.29, -0.2), ((deck + mids[0], deck + mids[1]), (deck + mids[0] + 0.09, deck + mids[1] + 0.09)), steel)
        for u in [p for p in self.style["curtain"]["posts"] if 0.0 < p < length]:
            h = self._crown_heights(side, u, u)[0]
            loc.box(solids, (u - 0.06, u + 0.06), (-0.33, -0.2), (deck, deck + h - 0.02), steel)
            top = 0.7 * h
            rings = [[loc.at(u - 0.035, b, deck + z), loc.at(u + 0.035, b, deck + z), loc.at(u + 0.035, b, deck + z + 0.09),
                      loc.at(u - 0.035, b, deck + z + 0.09)] for b, z in ((-1.3 - top * 0.25, 0.0), (-0.31, top))]
            solids.closed_loft(rings, steel)

    def crown(self):
        n, deck = self.n, self.floor_z(self.n)
        for side in SIDE_NAMES:
            self._band(n, {}, side)
            self._crown_side(side)
        for corner in ((False, False), (True, False), (False, True), (True, True)):
            h = self.crown_height(self.depth if corner[1] else 0.0)
            self._corner(self.fit[n], corner, (deck - (self.rise - self.ceiling), deck + h + 0.07))

    def roof(self):
        super().roof()
        self.crown()

    # ----- the pieces that are not a storey's ------------------------------------------------------------------------------------
    def glass_guard(self, k, start, end):
        """A glass guard 1.07 m high on a floor's open edge: posts, a pane and a top rail."""
        z = self.floor_z(k)
        dx, dy = end[0] - start[0], end[1] - start[1]
        length = math.hypot(dx, dy)
        du = (dx / length, dy / length)
        loc = bp.Local(start, du, (-du[1], du[0]), z)
        body, steel = self.levels[k], self.colours["rail"]
        n = max(1, math.ceil(length / 1.5))
        for i in range(n + 1):
            u = 0.03 + (length - 0.06) * i / n
            loc.box(body, (u - 0.025, u + 0.025), (-0.025, 0.025), (0.0, bp.GUARD_H - 0.03), steel)
        loc.box(body, (0.0, length), (-0.008, 0.008), (0.06, bp.GUARD_H - 0.05), self.colours[K_GLASS])
        loc.box(body, (0.0, length), (-0.035, 0.035), (bp.GUARD_H - 0.05, bp.GUARD_H), steel)

    def canopy(self):
        """The canopy on posts before the entrance: style["curtain"]["canopy"] = (u along the front, width, depth, height over the floor)."""
        u, width, depth, height = self.style["curtain"]["canopy"]
        loc = bp.Local(at("x", 0.0, u, MULLION_B[1] * -1), (1, 0), (0, -1), self.floor_z(0))
        bf.canopy_on_posts(self.fit[0], loc, (width, depth), height, self.colours)

    def extras(self):
        super().extras()
        if "canopy" in self.style["curtain"]:
            self.canopy()
        for level, lines in self.plan.get("glass_guards", {}).items():
            for start, end in lines:
                self.glass_guard(level, start, end)
