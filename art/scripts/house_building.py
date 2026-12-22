"""A house: big_building.Building with clapboard or plain walls, the outside pieces of a house and its own roof.

Without a roof "kind" the last storey of the plan lies under a gable roof (the Cape Cod): its walls are cut at the slopes; its floor entry has
"knee" [(line, [(x0, x1)])], the low walls along x. Every other kind of roof stands over a last storey that is like the others:
  roof      {"kind": "hip", "slope", "over"}, with "dormer" and "dormers" [(x, False)] for dormers on its front slope (see house_roof.Dormer)
            {"kind": "gable", "ridge": "x" or "y", "slope", "over"}
            {"kind": "flat", "front", "back", "sides": the parapet's heights}
            "scuppers": [] on every kind (big_building asks for them)
  roof      (under-roof kind) {"gable": see house_roof.Roof, "dormer", "dormers": [(x, on the back)], "knee": the far face of the front knee wall}
Further plan keys, all but porch_steps left out where the house has none:
  chimney      {"breast": house_parts.fireplace's spec, "shaft": {"x", "y"}, "above"}: the Cape's chimney in the middle
  chimneys     [{"side": "west" or "east", "y", "depth", "above"}]: brick chimneys outside a gable end
  fireplaces   [{"x", "y", "niche", "west"}]: as a breast, on the east wall, or mirrored onto the west wall
  porch        see house_porch
  porch_steps  [(side, u)]: the outside doors that get steps; "stoop": True gives them rails
  wainscot     brick up to this height over the floor, round the house
  board        the height of a clapboard row, None for a plain wall (no boards, no corner boards)
  brackets     True: braces under the gable ends' eaves
  trim_proud   how far window and door trim stands off the wall, where the wall's skin is deeper than clapboards
  flush        True: nothing stands out past the side walls (they are party walls)
An outer window may carry a sixth value: True for shutters, "picture" for a picture window. An outer opening ("garage", u, width, height) is a
door that tips up.
"""

import math

import big_parts as bp
import big_outline as bo
import house_caps as hc
import house_parts as hp
import house_porch as hpo
import house_roof as hr
import house_trim as ht
from big_building import Building, K_FRAME, K_INSIDE, K_WINDOW, at

K_FRONT, K_BACK, K_WEST, K_EAST = "front", "back", "west", "east"
K_TRIM, K_WALL, K_ROOF = "trim", "wall", "roof"
K_CHIMNEY, K_GROUND, K_KNEE, K_LOW, K_ROOM = "chimney", "ground", "knee", "low", "room"
K_SHAFT = "shaft"
K_WAINSCOT, K_DEPTH, K_CHIMNEYS, K_RIDGE, K_STONE = "wainscot", "depth", "chimneys", "ridge", "stone"
K_GARAGE, K_ROOMS, K_HIP, K_GABLE, K_FLAT = "garage", "rooms", "hip", "gable", "flat"
K_OPEN, K_DOWNSPOUT, K_SPOUT, K_LINTELS = "open", "downspout", "hardware", "lintels"
HALF = 0.1                   # half of the outside wall
CORNER = 0.14                # the corner boards
CORNER_OUT = 0.04
FRIEZE = 0.14
BASE_OUT = 0.04
BRACE = (0.5, 0.66, 0.065)          # an eave brace: how far out, how far down, half its thickness
SINK = 0.002
OUTWARD = {K_FRONT: (0, -1), K_BACK: (0, 1), K_WEST: (-1, 0), K_EAST: (1, 0)}
BATH_DOOR = "DoorBath"


class House(Building):
    def __init__(self, name, plan, style):
        super().__init__(name, plan, style)
        spec = plan[K_ROOF]
        self.kind = spec.get("kind", K_ROOMS)
        self.gable = None
        if self.kind == K_ROOMS:
            self.gable = hr.Roof(spec["gable"], self.floor_z(self.n - 1), self.width, self.depth)
        elif self.kind == K_GABLE:
            self.gable = hc.gable_shape(self.width, self.depth, self.floor_z(self.n), spec)

    def under_roof(self, k):
        """Whether storey k lies under the roof, its walls cut at the slopes."""
        return self.kind == K_ROOMS and k == self.n - 1

    def eave_sides(self):
        """The sides over which the roof runs level."""
        if self.kind != K_GABLE:
            return tuple(OUTWARD)
        return (K_FRONT, K_BACK) if self.plan[K_ROOF][K_RIDGE] == "x" else (K_WEST, K_EAST)

    # ----- the faces of the house ------------------------------------------------------------------------------------
    def face(self, side):
        """Local axes on an outside face: a is the plan coordinate along it, b outwards, z the height over the ground."""
        out = OUTWARD[side]
        if side in (K_FRONT, K_BACK):
            line = -HALF if side == K_FRONT else self.depth + HALF
            return bp.Local((0.0, line), (1, 0), out, 0.0)
        line = -HALF if side == K_WEST else self.width + HALF
        return bp.Local((line, 0.0), (0, 1), out, 0.0)

    def length(self, side):
        return self.width if side in (K_FRONT, K_BACK) else self.depth

    def _openings(self, k, side):
        return self.plan_of(k)["outer"].get(side, [])

    def _window_loc(self, side, opening, z):
        u, width, sill = opening[1:4]
        face = self.face(side)
        return bp.Local(face.point(u - width / 2, 0.0), face.du, face.dv, z + sill)

    def _bare(self, side):
        """[(u0, u1, z0, z1)] of the trim on a face, where no clapboard goes."""
        out = []
        wainscot = self.plan.get(K_WAINSCOT)
        if wainscot:
            out.append((-1.0, self.length(side) + 1.0, 0.0, self.plan[K_GROUND] + wainscot + 0.06))
        for k in range(self.n):
            for o in self._openings(k, side):
                out += self._bare_round(o, self.floor_z(k))
        out += [(*spec["y"], 0.0, self.floor_z(self.n + 1)) for spec in self.plan.get(K_CHIMNEYS, []) if spec["side"] == side]
        return out

    def _bare_round(self, o, z):
        """The same round one outer opening on the floor at z."""
        if o[0] == K_GARAGE:
            half = self._garage_half(o)
            return [(o[1] - half, o[1] + half, z, z + o[3] + bp.HEAD_GAP + bp.LINING)]
        if o[0] != K_WINDOW:
            half = self._door_half(o) + 0.14
            head = 0.55 if self.plan.get("pediment") else 0.27
            return [(o[2] - half, o[2] + half, z, z + self.leaf_size(o[1])[1] + head)]
        u, width, sill, h = o[1:5]
        u0, low = u - width / 2, z + sill
        out = [(u0 - hp.SURROUND, u0 + width + hp.SURROUND, low - 0.07, low + h + 0.11)]
        if len(o) > 5 and o[5] is True:
            out += [(*span, low, low + h) for span in hp.shutter_spans(u0, width)]
        return out

    def _proud(self):
        """How far the trim round the windows and outside doors stands off the wall (plan "trim_proud")."""
        return self.plan.get("trim_proud", hp.PROUD)

    def _door_half(self, opening):
        return self._clear(opening) / 2 + bp.LINING

    def _doorway(self, opening):
        """(u0, u1) of what a doorway or an open doorway takes of its wall: no board runs through it."""
        if opening[0] == K_OPEN:
            return opening[1] - opening[2] / 2, opening[1] + opening[2] / 2
        half = self._door_half(opening)
        return opening[2] - half, opening[2] + half

    def _open_frame(self, body, run, opening, z):
        """The frame of an open doorway, as a door has: it lines the reveal and stands flush with both faces of the wall."""
        axis, line, thick = run
        u, width, height = opening[1:4]
        clear = width - 2 * bp.LINING
        along = (1, 0) if axis == "x" else (0, 1)
        out = (0, 1) if axis == "x" else (1, 0)
        origin = at(axis, line, u - clear / 2, thick / 2 + bp.KNUCKLE)
        bp.door_frame(body, bp.Local(origin, along, out, z, clear, height - bp.HEAD_GAP - bp.LINING), clear, thick, self.colours)

    def clad(self, soup, side, z, gable=False, bare=()):
        """Clapboards on one face over z. On a gable end above the eaves they end under the frieze of the slopes."""
        board = self.plan.get("board", hp.BOARD)
        if board is None:
            return
        edge = CORNER - HALF

        def span(height):
            if not gable:
                return edge, self.length(side) - edge
            y = max(edge, self.gable.y_of(height + FRIEZE))
            return (y, self.gable.depth - y) if y < self.gable.depth / 2 else None

        hp.clapboards(soup, self.face(side), z, self.plan[K_GROUND], span, [*self._bare(side), *bare], self.colours[K_WALL], board)

    def _corners(self, soup, z):
        """The corner boards over the heights z."""
        if self.plan.get("board", hp.BOARD) is None:
            return
        trim = self.colours[K_TRIM]
        for x, way in ((-HALF, 1), (self.width + HALF, -1)):
            for y, turn in ((-HALF, 1), (self.depth + HALF, -1)):
                out_x, out_y = x - way * CORNER_OUT, y - turn * CORNER_OUT
                soup.box(tuple(sorted((out_x, x + way * CORNER))), tuple(sorted((out_y, y))), z, trim)
                soup.box(tuple(sorted((out_x, x))), tuple(sorted((y, y + turn * CORNER))), z, trim)

    # ----- windows and doors -----------------------------------------------------------------------------------------
    def _window(self, body, seg, opening, z, sill_stone=True):
        side = self.side(seg)
        width, _, h = opening[2:5]
        loc = self._window_loc(side, opening, z)
        spec = self.style[K_WINDOW]
        kind = opening[5] if len(opening) > 5 else None
        self._glazing(kind)(body, loc, (width, h), spec[K_DEPTH], self.colours)
        low = z + opening[3]
        under_roof = self.under_roof(self._level_of(z))
        hp.window_trim(body, loc, (width, h), self.colours, head=not under_roof, proud=self._proud())
        if under_roof:                                          # the window reaches the cut: its head goes with the roof
            hp.window_head(self.levels[self.n], bp.Local(loc.origin, loc.du, loc.dv, low), (width, h), self.colours, self._proud())
        head = self.levels[self.n] if under_roof else body
        ht.casing(body, head, loc, -2 * HALF, (width, h), self.colours[K_FRAME])
        if side == K_BACK and self.plan.get(K_LINTELS):
            stone = self.colours[K_TRIM]
            loc.box(body, (-0.16, width + 0.16), (0.0, 0.07), (h + 0.1, h + 0.28), stone)
            loc.box(body, (-0.14, width + 0.14), (0.0, 0.11), (-0.15, -0.055), stone)
        if kind is True:
            hp.shutters(body, loc, (width, h), self.colours["shutter"])

    def _glazing(self, kind):
        """What fills a window of this kind: called as house_parts.sash_window."""
        return hp.picture_window if kind == "picture" else hp.sash_window

    def _outer_trim(self, body, loc, opening, half, height):
        """The trim outside round an outside door's opening, `half` wide each side of a = 0 and `height` high."""
        hp.door_trim(body, loc, half, height, self.colours, self._proud())

    def _outer_line(self, line):
        """Whether a wall along x on this line is the front or the back wall."""
        return math.isclose(line, 0.0) or math.isclose(line, self.depth)

    def _door_name(self, k, run, u, way):
        axis, line = run[:2]
        if axis == "x" and self._outer_line(line):
            return "MainDoor" if math.isclose(line, 0.0) else "BackDoor"
        name, behind = super()._door_name(k, run, u, way), super()._door_name(k, run, u, -way)
        return behind if behind.startswith(BATH_DOOR) and not name.startswith(BATH_DOOR) else name     # a bath's door is the bath's, opening out too

    def _door(self, body, k, run, opening, z):
        axis, line = run[:2]
        if axis != "x" or not self._outer_line(line):
            super()._door(body, k, run, opening, z)
            return
        inside = self.colours
        self.colours = dict(inside, frame=inside[K_TRIM])          # an outside door's lining is outside trim
        super()._door(body, k, run, opening, z)
        self.colours = inside
        side = K_FRONT if math.isclose(line, 0.0) else K_BACK
        face = self.face(side)
        loc = bp.Local(face.point(opening[2], 0.0), face.du, face.dv, z)
        half, height = self._door_half(opening), self.leaf_size(opening[1])[1] + bp.HEAD_GAP + bp.LINING
        self._outer_trim(body, loc, opening, half, height)
        if side == K_BACK and self.plan.get(K_LINTELS):
            loc.box(body, (-half - 0.22, half + 0.22), (0.0, 0.1), (height + 0.219, height + 0.38), self.colours[K_TRIM])
        if self.plan.get("pediment") and side == K_FRONT:
            wide = half + 0.19
            section = [(loc.origin[0] - wide, z + height + 0.219), (loc.origin[0] + wide, z + height + 0.219), (loc.origin[0], z + height + 0.52)]
            hp.prism_y(body, section, (-HALF - 0.08, -HALF + SINK), self.colours[K_TRIM])
        inner = bp.Local(face.point(opening[2] - half, 0.0), face.du, face.dv, z)
        ht.casing(body, body, inner, -2 * HALF, (2 * half, height), self.colours[K_FRAME], sill=False)

    # ----- the garage ------------------------------------------------------------------------------------------------
    @staticmethod
    def _garage_half(opening):
        return opening[2] / 2 + bp.GAP + bp.LINING

    def _hole(self, opening, z):
        if opening[0] != K_GARAGE:
            return super()._hole(opening, z)
        half = self._garage_half(opening)
        return opening[1] - half, opening[1] + half, z, z + opening[3] + bp.HEAD_GAP + bp.LINING

    def _opening(self, k, run, opening, seg=None):
        if opening[0] == K_GARAGE:
            self._garage(self.fit[k], k, self.side(seg), opening, self.floor_z(k))
        elif opening[0] == K_OPEN:
            self._open_frame(self.fit[k], run, opening, self.floor_z(k))
        else:
            super()._opening(k, run, opening, seg)

    def _garage(self, body, k, side, opening, z):
        """A sectional door in one piece that tips up under its head, with a row of lights."""
        u, width, height = opening[1:4]
        face = self.face(side)
        loc = bp.Local(face.point(u - width / 2 - bp.GAP, bp.KNUCKLE), face.du, face.dv, z, width, height)      # on the front face
        role = self.role("GarageDoor")
        top = z + bp.UNDER + height
        leaf = self.part_soup(role, (*face.point(u, bp.KNUCKLE), top), "hinge", "x", -88.0, k)
        out = -bp.KNUCKLE
        a = (bp.GAP, bp.GAP + width)
        paint = self.colours["garage"]
        rows = 4
        row = height / rows
        spans = [(left, left + (width - 0.06) / 4 - 0.06) for left in (a[0] + 0.06 + m * (width - 0.06) / 4 for m in range(4))]
        top_low = bp.UNDER + (rows - 1) * row + 0.04
        self._leaf(leaf, a, (bp.UNDER, bp.UNDER + height), (spans, (top_low + 0.02, top_low + row - 0.1)), (loc, out))
        for n in range(rows):
            low = bp.UNDER + n * row + 0.04
            for span in spans:
                if n == rows - 1:
                    middle = out - bp.LEAF_T / 2
                    loc.box(leaf, span, (middle - 0.003, middle + 0.003), (low + 0.02, low + row - 0.1), self.colours["glass"])
                    loc.ring(leaf, (span[0] - 0.02, span[1] + 0.02, low, low + row - 0.08),
                             (span[0] + 0.01, span[1] - 0.01, low + 0.03, low + row - 0.11), (out - SINK, out + 0.012), self.colours[K_TRIM])
                else:
                    loc.box(leaf, span, (out - SINK, out + 0.01), (low, low + row - 0.08), paint)
        for n in range(1, rows):                                                   # the joints between its sections
            loc.box(leaf, (a[0] + 0.02, a[1] - 0.02), (out - SINK, out + 0.014), (bp.UNDER + n * row - 0.012, bp.UNDER + n * row + 0.012),
                    self.colours["hardware"])
        loc.box(leaf, (width / 2 - 0.1, width / 2 + 0.1), (out + 0.009, out + 0.04), (0.2, 0.24), self.colours["hardware"])
        bp.door_frame(body, loc, width + 2 * bp.GAP, 2 * HALF, dict(self.colours, frame=self.colours[K_TRIM]))

    def _leaf(self, leaf, along, up, lights, face):
        """The garage door's slab over along x up, open where its lights are: lights = ([their spans along], their span up), face = (the
        Local, b of the front)."""
        (spans, (low, high)), (loc, out) = lights, face
        depth, paint = (out - bp.LEAF_T, out), self.colours["garage"]
        loc.box(leaf, along, depth, (up[0], low), paint)
        loc.box(leaf, along, depth, (high, up[1]), paint)
        edges = [along[0], *(x for span in spans for x in span), along[1]]
        for i in range(0, len(edges), 2):
            loc.box(leaf, (edges[i], edges[i + 1]), depth, (low, high), paint)

    # ----- the storeys -----------------------------------------------------------------------------------------------
    def storey(self, k):
        if self.under_roof(k):
            self._upper(k)
            return
        super().storey(k)
        z = self.floor_z(k)
        top = z + self.ceiling
        eaves = k == self.n - 1 and self.kind != K_ROOMS
        for side in OUTWARD:
            frieze = eaves and side in self.eave_sides() and self.kind != K_FLAT
            self.clad(self.fit[k], side, (z, top - 0.02 if frieze else top))
        self._corners(self.fit[k], (z, top))
        self._downspout(self.fit[k], (z, top))
        chimney = self.plan.get(K_CHIMNEY)
        if chimney:
            hp.fireplace(self.fit[k], chimney["breast"], (z, top), self.colours)
        if k == 0:
            for spec in self.plan.get("fireplaces", []):
                self._fireplace(self.fit[k], spec, (z, top))
            if self.plan.get(K_WAINSCOT):
                self._wainscot(self.fit[k])
        self._outer_chimneys(self.fit[k], (z, top))
        self._baseboards(self.fit[k], k)

    def band(self, k):
        super().band(k)
        if self.kind == K_ROOMS:
            return
        z = self.floor_z(k)
        low = z - (self.rise - self.ceiling)
        soup = self.levels[k]
        for side in OUTWARD:
            level = k == self.n and side in self.eave_sides() and self.kind != K_FLAT
            self.clad(soup, side, (low, z - hc.FRIEZE - hc.UNDER if level else z))
        self._corners(soup, (low, z - hc.UNDER if k == self.n else z))
        self._downspout(soup, (low, z))
        self._outer_chimneys(soup, (low, z))
        if self.plan.get("belt"):
            for side in (K_FRONT, K_BACK):
                inset = SINK if self.plan.get("flush") else 0.0           # not in the plane of a party wall
                self.face(side).box(soup, (-HALF + inset, self.width + HALF - inset), (-SINK, 0.05), (z - 0.1, z + 0.06), self.colours[K_TRIM])

    def _downspout(self, soup, z):
        """A rainwater pipe down the back wall over z, at u = the plan's "downspout"."""
        u = self.plan.get(K_DOWNSPOUT)
        if u is None:
            return
        face = self.face(K_BACK)
        face.box(soup, (u - 0.045, u + 0.045), (0.03, 0.11), z, self.colours[K_SPOUT])
        for h in [z[0] + 0.25 + 1.1 * n for n in range(int((z[1] - z[0] - 0.25) / 1.1) + 1)]:         # its straps
            face.box(soup, (u - 0.07, u + 0.07), (-SINK, 0.115), (h, min(h + 0.05, z[1])), self.colours[K_SPOUT])

    def _fireplace(self, soup, spec, z):
        if not spec.get("west"):
            hp.fireplace(soup, spec, z, self.colours)
            return
        part = bp.Solids()
        hp.fireplace(part, spec, z, self.colours)                   # built on the east wall, then mirrored
        first = len(soup.verts)
        soup.verts.extend((self.width - x, y, h) for x, y, h in part.verts)
        soup.faces.extend(tuple(first + v for v in face[::-1]) for face in part.faces)
        soup.colours.extend(part.colours)

    def _chimney_rect(self, spec):
        deep = spec[K_DEPTH]
        x = (-HALF - deep, -HALF) if spec["side"] == K_WEST else (self.width + HALF, self.width + HALF + deep)
        return {"x": x, "y": spec["y"]}

    def _outer_chimneys(self, soup, z):
        for spec in self.plan.get(K_CHIMNEYS, []):
            rect = self._chimney_rect(spec)
            soup.box(rect["x"], rect["y"], z, self.colours[K_CHIMNEY])

    def _wainscot_gaps(self, side):
        """[(u0, u1)] of the doors on one face, where the brick stops."""
        gaps = []
        for o in self._openings(0, side):
            if o[0] == K_GARAGE:
                gaps.append((o[1] - self._garage_half(o), o[1] + self._garage_half(o)))
            elif o[0] != K_WINDOW:
                half = self._door_half(o) + 0.14
                gaps.append((o[2] - half, o[2] + half))
        return gaps

    def _wainscot(self, soup):
        """Brick from the floor up to the windows' sills, with a stone ledge."""
        floor, high = self.plan[K_GROUND], self.plan[K_WAINSCOT]
        for side in OUTWARD:
            face = self.face(side)
            over = 0.05 if side in (K_FRONT, K_BACK) else 0.0
            for a, b in bp.stretches(-HALF - over, self.length(side) + HALF + over, self._wainscot_gaps(side)):
                face.box(soup, (a, b), (-SINK, 0.05), (floor - 0.006, floor + high), self.colours["plinth"])
                left = 0.0 if a > 0 else over / 2
                right = 0.0 if b < self.length(side) else over / 2
                face.box(soup, (a - left, b + right), (-SINK, 0.065), (floor + high, floor + high + 0.06), self.colours[K_STONE])

    def stair(self, k, frame):
        super().stair(k, frame)
        if self.flight_up(frame.spec, k):
            u0, u1, _ = self.hall(frame)
            here, above = bp.Solids(), bp.Solids()
            ht.newels(here, above, u0, u1, frame.first, self.floor_z(k), frame.width, self.risers, self.step_size, self.colours["rail"])
            frame.turn(self.steps[k], here)
            frame.turn(self.steps[k + 1], above)

    # ----- the woodwork inside ---------------------------------------------------------------------------------------
    def _walls(self, k):
        """(walls as house_trim takes them, {(axis, line): the doors' gaps}) of storey k."""
        floor, half = self.plan_of(k), self.inner_thickness / 2
        walls = [("y", x, HALF, 0.0, self.depth) for x in (0.0, self.width)]
        gaps = {}
        for axis, line, u0, u1, openings, *_ in floor["walls"]:
            walls.append((axis, line, half, u0, u1))
            gaps.setdefault((axis, line), []).extend(self._doorway(o) for o in openings)
        if not self.under_roof(k):
            walls += [("x", y, HALF, 0.0, self.width) for y in (0.0, self.depth)]
            for side, key in ((K_FRONT, ("x", 0.0)), (K_BACK, ("x", self.depth)), (K_WEST, ("y", 0.0)), (K_EAST, ("y", self.width))):
                gaps.setdefault(key, []).extend(self._outer_gap(o) for o in self._openings(k, side) if o[0] != K_WINDOW)
        for line, spans in floor.get(K_KNEE, []):
            walls += [("x", line, half, *self._to_bays(line, span)) for span in spans]
        return walls, gaps

    def _outer_gap(self, opening):
        """The same for an outside door, with its casing."""
        if opening[0] == K_GARAGE:
            half = self._garage_half(opening)
            return opening[1] - half, opening[1] + half
        u0, u1 = self._doorway(opening)
        return u0 - ht.CASE, u1 + ht.CASE

    def _to_bays(self, line, span):
        """A low wall's span, run on over the end of a dormer's bay beside it to the bay's side wall."""
        u0, u1 = span
        for d in self._dormers():
            if d.back == (line > self.depth / 2):
                if abs(u1 - (d.x - d.half)) < 1e-6:
                    u1 = d.x - d.inner + ht.BASE_T
                if abs(u0 - (d.x + d.half)) < 1e-6:
                    u0 = d.x + d.inner - ht.BASE_T
        return u0, u1

    def _keep_out(self, k):
        """The rects with no baseboard: the flights (the whole well upstairs) and the chimney."""
        out = []
        for frame in self.frames():
            u0, u1, _ = self.hall(frame)
            wide, run = (u0, u0 + frame.width), bp.run_of(self.risers, self.step_size[1])
            x, y = frame.rect(wide, (frame.first, frame.first + run)) if k == 0 else frame.rect((u0, u1), (frame.first, frame.back))
            out.append(((x[0] - self.inner_thickness, x[1]), y) if k == 0 else (x, y))
        chimney = self.plan.get(K_CHIMNEY)
        if chimney:
            spec = chimney["breast" if k == 0 else K_SHAFT]
            out.append((spec["x"], spec["y"]))
        for spec in self.plan.get("fireplaces", []) if k == 0 else []:
            x0, x1 = spec["x"]
            out.append(((self.width - x1 - 0.1, self.width - x0 + 0.4) if spec.get("west") else (x0 - 0.4, x1 + 0.1), spec["y"]))
        return out

    def _baseboards(self, soup, k):
        walls, gaps = self._walls(k)
        rooms = [room[2:] for room in self.rooms(k) if room[1] != "eaves"]
        ht.baseboards(soup, walls, rooms, gaps, self._keep_out(k), self.floor_z(k), self.colours[K_FRAME])

    def _upper(self, k):
        """The floor under the roof: low outer walls, gable ends up to the cut, partitions, knee walls and dormer bases."""
        soup, z = self.fit[k], self.floor_z(k)
        roof, floor = self.gable, self.plan_of(k)
        self._eave_walls(soup)
        self._gable_walls(soup, k)
        for axis, line, u0, u1, openings, *rest in floor["walls"]:
            run = (axis, line, rest[0] if rest else self.inner_thickness)
            holes = [self._hole(o, z) for o in openings]
            self._roof_wall(soup, run, (u0, u1), self.gable.spec["flat"], holes, self.style[K_INSIDE][K_ROOM])
            for o in openings:
                self._opening(k, run, o)
        half = self.inner_thickness / 2
        for line, spans in floor[K_KNEE]:
            for span in spans:
                self._roof_wall(soup, ("x", line, 2 * half), span, roof.spec[K_LOW], [], self.style[K_INSIDE][K_ROOM])
        for frame in self.frames():
            self.stair(k, frame)
        self._dormer_bases(soup)
        self._baseboards(soup, k)
        self._upper_skin(soup, z)
        self._upper_slots(k)

    def _roof_wall(self, soup, run, along, cap, holes, paint, base=None):
        """A wall under the roof from the floor (or base) to the slopes or `cap`, round the holes. run = (axis, line, thickness)."""
        axis = run[0]
        z = self.floor_z(self.n - 1) if base is None else base
        marks = self._wall_marks(axis, along, cap, holes)
        for a, b in zip(marks, marks[1:]):
            hole = next((h for h in holes if h[0] < (a + b) / 2 < h[1]), None)
            parts = [(z, None)] if hole is None else [(z, hole[2]), (hole[3], None)]
            for low, high in parts:
                self._roof_piece(soup, run, (a, b), (low, high), (cap, paint))

    def _wall_marks(self, axis, along, cap, holes):
        """Where such a wall is cut: its ends, the holes' sides and, across the slopes, where they reach `cap`."""
        marks = {along[0], along[1], *[u for h in holes for u in h[:2] if along[0] < u < along[1]]}
        if axis == "y":
            y1 = self.gable.y_of(self.gable.floor + cap)
            marks |= {y for y in (y1, self.depth - y1, self.depth / 2) if along[0] < y < along[1]}
        return sorted(marks)

    def _roof_piece(self, soup, run, span, heights, top):
        """One piece between two cuts, from heights[0] to heights[1] or (None) up to top = (cap, paint)."""
        axis, line, thick = run
        (a, b), (low, high), (cap, paint) = span, heights, top
        lo, hi = line - thick / 2, line + thick / 2
        if axis == "x":
            outline = [(lo, low), (hi, low), *self._head(lo, hi, cap, high)[::-1]]
            hp.prism_x(soup, outline, (a, b), paint)
            return
        if high is not None and high - low <= 0.01:
            return
        head = [(a, high), (b, high)] if high else self.gable.profile(a, b, cap)
        if high is None and head[0][1] - low < 0.01 and head[-1][1] - low < 0.01:
            return
        hp.prism_x(soup, [(a, low), (b, low), *head[::-1]], (lo, hi), paint)

    def _head(self, y0, y1, cap, flat):
        """[(y, z)] of the top of a wall seen across its thickness: level at `flat`, else under the slope."""
        return [(y0, flat), (y1, flat)] if flat is not None else self.gable.profile(y0, y1, cap)

    def _eave_walls(self, soup):
        """The front and back walls of the floor under the roof, low under the eaves."""
        for line, out in ((0.0, -1), (self.depth, 1)):
            self._roof_wall(soup, ("x", line, 2 * HALF), (-HALF, self.width + HALF), self.gable.spec[K_LOW], [],
                            self._outer_paint((0, out)))

    def _outer_paint(self, out):
        wall, inside = self.colours[K_WALL], self.style[K_INSIDE][K_ROOM]
        return lambda normal: inside if normal[0] * out[0] + normal[1] * out[1] < -0.5 else wall

    def _gable_walls(self, soup, k):
        z = self.floor_z(k)
        low = self.gable.spec[K_LOW]
        for seg in self.outline(k):
            side = self.side(seg)
            if side not in (K_WEST, K_EAST):
                continue
            openings = self._openings(k, side)
            holes = [self._hole(o, z) for o in openings]
            out, inner = OUTWARD[side], HALF / 2
            span = (HALF, self.depth - HALF)
            self._roof_wall(soup, ("y", seg.line + out[0] * inner, HALF), span, low, holes, self._outer_paint(out))
            self._roof_wall(soup, ("y", seg.line - out[0] * inner, HALF), span, low, holes, self.style[K_INSIDE][K_ROOM])
            for o in openings:
                self._window(soup, seg, o, z)

    def _upper_skin(self, soup, z):
        """The outside of what the upper storey's node holds: the band over the first floor and the low walls above."""
        low = z - (self.rise - self.ceiling)
        eave = self.gable.under(-HALF)
        frieze = eave - FRIEZE
        for side in (K_FRONT, K_BACK):
            self.clad(soup, side, (low, frieze))
            face = self.face(side)
            face.box(soup, (-HALF, self.width + HALF), (-0.002, 0.035), (frieze, eave), self.colours[K_TRIM])
        for side in (K_WEST, K_EAST):
            self.clad(soup, side, (low, z + self.gable.spec[K_LOW]), gable=True)
        self._corners(soup, (low, eave))
        chimney = self.plan[K_CHIMNEY][K_SHAFT]
        soup.box(chimney["x"], chimney["y"], (low, z + self.gable.spec[K_LOW]), self.colours[K_CHIMNEY])

    def _dormers(self):
        spec = self.plan[K_ROOF]
        return [hr.Dormer(self.gable, x, spec["dormer"], back) for x, back in spec["dormers"]]

    def _sided(self, soup, back, build):
        """build(soup) makes a piece of the front half of the roof; on the back it is that mirrored."""
        if not back:
            build(soup)
            return
        part = bp.Solids()
        build(part)
        hp.mirrored(soup, part, self.depth)

    def _dormer_bases(self, soup):
        for dormer in self._dormers():
            paint = dict(self.colours, inside=self.style[K_INSIDE][K_ROOM])
            self._sided(soup, dormer.back, lambda part, d=dormer, paint=paint: self._bay(part, d, paint))

    def _bay(self, soup, d, paint):
        knee = self.plan[K_ROOF][K_KNEE]
        hr.dormer_base(soup, d, knee, paint)
        ht.alcove_boards(soup, d.x, d.inner, d.face + d.wall, knee, d.roof.floor, self.colours[K_FRAME])

    def _upper_slots(self, k):
        z = self.floor_z(k)
        for name, kind, x0, x1, y0, y1 in self.rooms(k):
            if name.endswith("+"):
                continue
            x, y = bo.shrink((x0, x1, y0, y1), self.footprint(k), self.outer_thickness / 2)
            if kind == "stair":
                self.stair_slot(name, k, self.stair_at((x0 + x1) / 2, (y0 + y1) / 2))
            else:
                size = (x[1] - x[0] - self.inner_thickness, y[1] - y[0] - self.inner_thickness, self.gable.spec["flat"])
                self._slot(name, (sum(x) / 2, sum(y) / 2, z), size)

    # ----- the roof --------------------------------------------------------------------------------------------------
    def roof(self):
        porch = self.plan.get("porch")
        if porch:
            hpo.roof(self.levels[self.n], porch, self.plan[K_GROUND], self.colours)
        if self.kind == K_ROOMS:
            self._rooms_roof()
        else:
            self._cap()

    def _cap(self):
        """The ceiling over the top storey, the band of wall round it and the roof on them."""
        n, spec = self.n, self.plan[K_ROOF]
        body, z = self.levels[n], self.floor_z(n)
        self.floors(n)
        self.band(n)
        if self.kind == K_HIP:
            hc.hip(body, self.width, self.depth, z, spec, self.colours)
            hc.frieze(body, self.width, self.depth, z, self.colours[K_TRIM], spec.get("crosses", []))
            self._hip_dormers(body, z, spec)
            self._cross_gables(body, z, spec)
            self._stacks(body, z, spec)
        elif self.kind == K_FLAT:
            hc.parapet(body, self.width, self.depth, z, spec, self.colours)
            u = self.plan.get(K_DOWNSPOUT)
            if u is not None:                       # the head the pipe starts from, under the back parapet's edge
                self.face(K_BACK).box(body, (u - 0.13, u + 0.13), (-SINK, 0.17), (z, z + 0.22), self.colours[K_SPOUT])
        else:
            self._gable_cap(body, z, spec)

    def _gable_cap(self, body, z, spec):
        hc.gable(body, self.gable, spec[K_RIDGE], self.colours, self.style[K_INSIDE][K_ROOM])
        along_x = spec[K_RIDGE] == "x"
        for side in self.eave_sides():                              # the board under each level eave
            self.face(side).box(body, (-HALF, self.length(side) + HALF), (-SINK, 0.035), (z - hc.FRIEZE - hc.UNDER, z + 0.01),
                                self.colours[K_TRIM])
        ends = (K_WEST, K_EAST) if along_x else (K_FRONT, K_BACK)
        attic = self.plan.get("attic_window")
        for side in ends:
            bare = []
            if attic and side == K_FRONT:
                bare = self._attic_window(body, z, attic)
            self.clad(body, side, (z, self.gable.under(self.gable.ridge)), gable=True, bare=bare)
            if self.plan.get("brackets"):
                span = self.gable.depth
                # the inner two stand high enough to clear the porch's own roof
                places = [(a, self.gable.under(min(a, span - a)) - 0.02) for a in (0.06, span * 0.35, span * 0.65, span - 0.06)]
                hc.brackets(body, self.face(side), places, self.colours[K_TRIM], BRACE)
        for chimney in self.plan.get(K_CHIMNEYS, []):
            top = self.gable.over_top(self.gable.ridge) + chimney["above"]
            hp.chimney_top(body, self._chimney_rect(chimney), (z, top), self.colours)

    def _attic_window(self, body, z, spec):
        """A small window in the front gable, dark behind its bars: spec (x of its middle, width, sill over the eaves, height). Returns what
        the clapboards leave bare."""
        x, width, sill, height = spec
        face = self.face(K_FRONT)
        loc = bp.Local(face.point(x - width / 2, 0.0), face.du, face.dv, z + sill)
        loc.box(body, (0.0, width), (-SINK, 0.02), (0.0, height), self.colours["soot"])
        for a in (width / 3, 2 * width / 3):
            loc.box(body, (a - 0.02, a + 0.02), (0.018, 0.045), (0.0, height), self.colours["sash"])
        loc.ring(body, (-0.08, width + 0.08, -0.08, height + 0.08), (0.0, width, 0.0, height), (-SINK, 0.055), self.colours[K_TRIM])
        return [(x - width / 2 - 0.08, x + width / 2 + 0.08, z + sill - 0.08, z + sill + height + 0.08)]

    def _hip_dormers(self, body, z, spec):
        for x, _ in spec.get("dormers", []):
            roof = self._hip_slope(z, spec)
            hc.dormer(body, roof, hr.Dormer(roof, x, spec["dormer"]), self.colours, self.style[K_WINDOW][K_DEPTH] - 0.04)

    def _cross_gables(self, body, z, spec):
        """The gables on the front wall (house_caps.cross_gable), their clapboards carried up from the storey's in the same rows."""
        for cross in spec.get("crosses", []):
            hc.cross_gable(body, z, spec, cross, self.colours)
            self._gable_boards(body, z, cross)

    def _gable_boards(self, body, z, cross):
        board = self.plan.get("board", hp.BOARD)
        if board is None:
            return
        x, wide, pitch = cross
        low = z - hc.UNDER

        def span(height):
            half = wide - max(0.0, height - low) / pitch
            return (x - half, x + half) if half > 0.03 else None

        rows = (z - hc.FRIEZE - hc.UNDER, low + pitch * wide)
        hp.clapboards(body, self.face(K_FRONT), rows, self.plan[K_GROUND], span, self._bare(K_FRONT), self.colours[K_WALL], board)

    def _stacks(self, body, z, spec):
        """Chimneys through a hipped roof, over the fireplaces: spec "stacks" [{"x", "y", "above": over the ridge}]."""
        over = spec["over"]
        ridge = self._hip_slope(z, spec).over_top(-HALF - over) + spec[hc.K_SLOPE] * (min(self.width, self.depth) / 2 + HALF + over)
        for stack in self.plan.get("stacks", []):
            hp.chimney_top(body, stack, (z, ridge + stack["above"]), self.colours)

    def _hip_slope(self, z, spec):
        """The Roof whose top is the hipped roof's front slope."""
        slope, over = spec[hc.K_SLOPE], spec["over"]
        shape = {"eave": hc.FASCIA - 0.1 + slope * (2 * HALF + over), hc.K_SLOPE: slope, "thick": 0.1, "over": over, "flat": 2.4, "low": 0.0}
        return hr.Roof(shape, z - hc.UNDER, self.width, self.depth)

    def _rooms_roof(self):
        body, roof = self.levels[self.n], self.gable
        paint = dict(self.colours, inside=self.style[K_INSIDE][K_ROOM])
        dormers = self._dormers()
        hr.slopes(body, roof, [hole for d in dormers for hole in d.holes()], paint)
        hr.flat_ceiling(body, roof, (HALF, self.width - HALF), paint)
        hr.edge_boards(body, roof, paint)
        cap = roof.spec[K_LOW]
        for side, x, way in ((K_WEST, (-HALF, HALF), 1), (K_EAST, (self.width - HALF, self.width + HALF), -1)):
            hr.gable_top(body, roof, x, cap, paint, way)
            self.clad(body, side, (roof.floor + cap, roof.under(self.depth / 2)), gable=True)
            hr.gable_frieze(body, roof, self.face(side).origin[0], paint, -way)
        for dormer in dormers:
            self._sided(body, dormer.back, lambda part, d=dormer: self._dormer_top(part, d, paint))
        for back in (False, True):
            self._sided(body, back, lambda part, back=back: self._shingles(part, dormers, back, paint))
        self._chimney(body)

    def _shingles(self, body, dormers, back, paint):
        x, (y0, y1) = self.plan[K_CHIMNEY][K_SHAFT]["x"], self.plan[K_CHIMNEY][K_SHAFT]["y"]
        stands = (*x, self.depth - y1 if back else y0)
        hr.courses(body, self.gable, [d for d in dormers if d.back == back], stands, paint)

    def _dormer_top(self, body, dormer, paint):
        d = dormer
        hr.dormer_walls(body, d, self.plan[K_ROOF][K_KNEE], paint)
        hr.dormer_roof(body, d, paint)
        hr.dormer_courses(body, d, paint)
        width, height = 2 * d.glass, d.head - d.sill
        loc = bp.Local((d.x - d.glass, d.face), (1, 0), (0, -1), d.sill)
        hp.sash_window(body, loc, (width, height), self.style[K_WINDOW][K_DEPTH] - 0.04, self.colours)
        hp.window_trim(body, loc, (width, height), self.colours)
        ht.casing(body, body, loc, -d.wall, (width, height), self.colours[K_FRAME])
        self._dormer_skin(body, d)

    def _dormer_skin(self, body, d):
        """Clapboards on a dormer's front and cheeks over the main slope, and its corner boards."""
        roof, trim = self.gable, self.colours[K_TRIM]
        foot = roof.over_top(d.face) - 0.03
        bare = [(d.x - d.glass - hp.SURROUND, d.x + d.glass + hp.SURROUND, d.sill - 0.07, d.head + 0.11)]

        def front(height):
            half = d.half - 0.1 if height <= d.plate else (d.ridge - height) / d.pitch - 0.1
            return (d.x - half, d.x + half) if half > 0.03 else None

        face = bp.Local((0.0, d.face), (1, 0), (0, -1), 0.0)
        hp.clapboards(body, face, (foot, d.ridge - 0.15), self.plan[K_GROUND], front, bare, self.colours[K_WALL])

        def cheek(height):
            y = roof.y_of(height - roof.thick)
            return (d.face + 0.07, y) if y > d.face + 0.1 else None

        for side in (-1, 1):
            edge = d.x + side * d.half
            face = bp.Local((edge, 0.0), (0, 1), (side, 0), 0.0)
            hp.clapboards(body, face, (foot, d.plate - 0.02), self.plan[K_GROUND], cheek, [], self.colours[K_WALL])
            body.box(tuple(sorted((edge - side * 0.09, edge + side * 0.035))), (d.face - 0.035, d.face), (foot, d.plate), trim)
            body.box(tuple(sorted((edge, edge + side * 0.035))), (d.face, d.face + 0.07), (foot, d.plate), trim)

    def _chimney(self, body):
        spec = self.plan[K_CHIMNEY]
        low = self.floor_z(self.n - 1) + self.gable.spec[K_LOW]
        top = self.gable.over_top(self.depth / 2) + spec["above"]
        hp.chimney_top(body, spec[K_SHAFT], (low, top), self.colours)

    # ----- the ground ------------------------------------------------------------------------------------------------
    def foundation(self):
        """The base under the outside walls with a ledge round it, the porch, the steps to the outside doors and the way up to a garage."""
        top = self.plan[K_GROUND]
        self._footing(top)
        for spec in self.plan.get(K_CHIMNEYS, []):
            rect = self._chimney_rect(spec)
            self.root.box(rect["x"], rect["y"], (-0.3, top), self.colours[K_CHIMNEY])
        self._downspout_foot(top)
        self._porch_and_steps(top)
        for side in OUTWARD:
            for o in self._openings(0, side):
                if o[0] == K_GARAGE:
                    self._drive(o, top)

    def _footing(self, top):
        """The brick base under the outside walls and its ledge."""
        brick = self.colours["plinth"]
        outer = -HALF - BASE_OUT
        flush = self.plan.get("flush", False)
        x0 = -HALF if flush else outer
        w, d = self.width - x0, self.depth - outer
        for x, y in (((x0, w), (outer, HALF)), ((x0, w), (self.depth - HALF, d)),
                     ((x0, HALF), (HALF, self.depth - HALF)), ((self.width - HALF, w), (HALF, self.depth - HALF))):
            self.root.box(x, y, (-0.3, top), brick)
        ledges = [((x0, w), (outer - 0.02, outer)), ((x0, w), (d, d + 0.02))] if flush else \
            [((outer - 0.02, w + 0.02), (outer - 0.02, outer)), ((outer - 0.02, w + 0.02), (d, d + 0.02)),
             ((outer - 0.02, outer), (outer, d)), ((w, w + 0.02), (outer, d))]
        for x, y in ledges:
            self.root.box(x, y, (top - 0.08, top - 0.004), brick)

    def _downspout_foot(self, top):
        u = self.plan.get(K_DOWNSPOUT)
        if u is None:
            return
        self._downspout(self.root, (0.1, top))
        self.face(K_BACK).box(self.root, (u - 0.045, u + 0.045), (0.03, 0.3), (0.04, 0.12), self.colours[K_SPOUT])

    def _porch_and_steps(self, top):
        porch = self.plan.get("porch")
        if porch:
            hpo.deck_and_posts(self.root, porch, top, self.colours)
        rail = self.colours["rail"] if self.plan.get("stoop") else None
        for side, u in self.plan["porch_steps"]:
            face = self.face(side)
            loc = bp.Local(at("x", face.origin[1], u, face.dv[1] * (BASE_OUT + 0.02)), face.du, face.dv, top)
            hpo.flight(self.root, loc, top, self.colours[K_STONE], rail, self.plan.get("step_width", 1.6))

    def _drive(self, opening, top):
        """A sloped apron from the ground up to the garage's floor."""
        u, half = opening[1], opening[2] / 2 + 0.2
        high = top - 0.007                                  # under the brick ledge, which ends at top - 0.004
        outline = [(-HALF - 1.5, -0.02), (-HALF - 0.01, -0.02), (-HALF - 0.01, high), (-HALF - 0.15, high), (-HALF - 1.5, 0.002)]
        hp.prism_x(self.root, outline, (u - half, u + half), self.colours[K_STONE])

    def extras(self):
        """A house has no extras of a public building."""
