"""The classical pieces of a walk-through building (a mixin of big_building.Building): a doorway with a stone surround, a porch with steps and a
ramp, free-standing columns and a pediment, window surrounds, a string course and a cornice, a hipped roof, high side steps, open floor edges and
the walls of a room taller than a storey, and a roof hatch with its ladder. Each is switched on by a key of the plan or the style.

  plan["porch"]    {"x": (x0, x1) of the platform, "out": its depth from the plinth, "ramp": the ramp's low end in x (west of the platform),
                    "ramp_wide": its width, "treads": the depth of each step}
  plan["portico"]  {"columns": [x], "y": their middles, "radius", "beam": (bottom, top), "apex": the pediment's ridge, "span": (x0, x1)}
  plan["guards"]   {level: [((x, y), (x, y))]}: guards on open floor edges
  plan["liners"]   {level: [(axis, line, (u0, u1), side, kind)]}: walls through the floor's depth beside an opening in it
  plan["hatch"]    {"level": storey, "at": (x, y of the ladder's foot on the wall)}
  plan["niches"]   {side: [(level, u, width, sill, height)]}: blind windows
  plan["pilasters"] {"sides": {side: [(u0, u1)]}, "depth", "top", "cornice"}: flat pilasters and a cornice on the walls of a lower wing
  style["strings"] {"levels": [k], "cornice": bool}: the pale band at those floors and the cornice under the roof
  style["hip"]     {"over", "rise", "eave"}: a hipped roof instead of the parapet on the top storey
  style["cupola"]  {"base", "stage"}: the widths of a louvred cupola astride the middle of the ridge
"""

import math

import big_parts as bp
import big_outline as bo

K_PORCH, K_PORTICO, K_STRINGS, K_HIP = "porch", "portico", "strings", "hip"
FRAME, GLASS, TRIM, RAIL = "frame", "glass", "trim", "rail"
SIDES = 12
STEP_OUT = 0.04
HALF = 0.15
PICKET = 0.11                 # between the middles of balusters
GUARD = bp.GUARD_H
ENTRANCE_CLEAR = 2 * bp.LEAF_W + 3 * bp.GAP
ENTRANCE_OPENING = ENTRANCE_CLEAR + 0.12


def classical_entrance(body, upper, leaves, loc, spec, colours):
    """Glass double doors in a stone surround with a transom light over them. Like big_parts.portal_entrance; returns the two hinge pivots."""
    half, door = spec["opening"] / 2, ENTRANCE_CLEAR / 2
    wall_t, top = spec["wall"], spec["height"]
    frame, trim = colours[FRAME], colours[TRIM]
    pivots = []
    for k, way in enumerate((1, -1)):
        pivot = bp.Local(loc.point(-way * door, bp.KNUCKLE), (way * loc.du[0], way * loc.du[1]), loc.dv, loc.floor)
        bp.glass_leaf(leaves[k], pivot, colours)
        bp.hinges(body, leaves[k], pivot, colours)
        pivots.append(pivot)
    bp.door_frame(body, bp.Local(loc.point(-door, bp.KNUCKLE), loc.du, loc.dv, loc.floor), ENTRANCE_CLEAR, wall_t, colours, lining=0.06)
    over = bp.LEAF_H + bp.HEAD_GAP + 0.05
    loc.ring(body, (-half, half, over, top), (-half + 0.05, half - 0.05, over + 0.05, top - 0.05), (-0.1, -0.04), frame)
    loc.box(body, (-half + 0.04, half - 0.04), (-0.076, -0.064), (over + 0.04, top - 0.04), colours[GLASS])
    loc.box(body, (-0.03, 0.03), (-0.1, -0.04), (over + 0.04, top - 0.04), frame)
    _door_surround(body, upper or body, loc, spec, trim)
    return pivots


def _door_surround(body, upper, loc, spec, trim):
    """Stone jambs on base blocks, a frieze over them and a flat hood on two consoles. The hood lies over the ceiling plane: it goes into `upper`."""
    half, top, cut = spec["opening"] / 2, spec["height"], spec["ceiling"]
    for side in (-1, 1):
        loc.box(body, tuple(sorted((side * half, side * (half + 0.2)))), (0.0, 0.13), (0.0, top), trim)
        loc.box(body, tuple(sorted((side * (half - 0.015), side * (half + 0.215)))), (0.0, 0.17), (0.0, 0.3), trim)
        console = tuple(sorted((side * (half + 0.04), side * (half + 0.17))))
        loc.box(body, console, (0.13, 0.28), (top - 0.34, top), trim)
        loc.box(body, console, (0.28, 0.44), (top - 0.14, top), trim)
    loc.box(body, (-half - 0.2, half + 0.2), (0.0, 0.16), (top, cut), trim)
    for side in (-1, 1):
        loc.box(body, tuple(sorted((side * (half + 0.04), side * (half + 0.17)))), (0.16, 0.46), (top, cut), trim)
    loc.box(upper, (-half - 0.32, half + 0.32), (0.0, 0.58), (cut, cut + 0.11), trim)
    loc.box(upper, (-half - 0.37, half + 0.37), (0.0, 0.63), (cut + 0.11, cut + 0.19), trim)


bp.ENTRANCES["classical"] = classical_entrance


class Portico:
    """Uses the building's plan, style, colours, root, levels and floor_z."""

    def surround(self, body, loc, size):
        """A stone frame round a window: loc as for the window, standing on the wall's face."""
        w, h = size
        trim = self.colours[TRIM]
        for a in ((-0.1, 0.0), (w, w + 0.1)):
            loc.box(body, a, (0.0, 0.05), (0.0, h), trim)
        loc.box(body, (-0.15, w + 0.15), (0.0, 0.09), (h, h + 0.14), trim)

    def niches(self):
        """Blind windows: the stone surround and sill round a field in the colour of the stone's joints. plan["niches"] = {side: [(level, u,
        width, sill, height)]}."""
        for side, found in self.plan["niches"].items():
            face = self._side_face(side)
            for k, u, w, sill, h in found:
                loc = bp.Local(face.point(u - w / 2, 0.0), face.du, face.dv, self.floor_z(k) + sill)
                loc.box(self.levels[k], (0.0, w), (0.0, 0.012), (0.0, h), self.colours["joint"])
                bp.window_sill(self.levels[k], loc, w, 0.0, self.colours)
                self.surround(self.levels[k], loc, (w, h))

    # ----- guards ----------------------------------------------------------------------------------------------------
    def guard_line(self, solids, start, end, z0, z1, colour):
        """A guard from start = (x, y) on the floor z0 to end on z1, straight along x or y, level or falling: two rails, pickets, end posts."""
        dx, dy = end[0] - start[0], end[1] - start[1]
        length = math.hypot(dx, dy)
        if length < 0.05:
            return
        ux, uy = dx / length, dy / length
        side = (-uy * 0.022, ux * 0.022)

        def point(t):
            return start[0] + ux * t, start[1] + uy * t, z0 + (z1 - z0) * t / length

        def bar(low, high):
            rings = []
            for t in (0.0, length):
                x, y, z = point(t)
                rings.append([(x - side[0], y - side[1], z + low), (x + side[0], y + side[1], z + low),
                              (x + side[0], y + side[1], z + high), (x - side[0], y - side[1], z + high)])
            solids.closed_loft(rings, colour)

        bar(0.04, 0.085)
        bar(GUARD - 0.05, GUARD)
        n = max(1, math.ceil((length - 0.05) / PICKET))
        for i in range(n + 1):
            t = 0.025 + (length - 0.05) * i / n
            x, y, z = point(t)
            post = 0.024 if i in (0, n) else 0.008
            base = z if i in (0, n) else z + 0.06
            solids.box((x - post, x + post), (y - post, y + post), (base - (0.02 if i in (0, n) else 0.0), z + GUARD - 0.03), colour)

    # ----- the porch: platform, steps and ramp ----------------------------------------------------------------------------
    def porch(self):
        """The platform before the front doors, the steps down from it, and a ramp of 1 in 12 along the wall to it."""
        spec = self.plan[K_PORCH]
        top, stone, rail = self.plan["ground"], self.colours["plinth"], self.colours[RAIL]
        x0, x1 = spec["x"]
        back = -HALF - STEP_OUT
        front = back - spec["out"]
        root = self.root
        root.box((x0, x1), (front, back), (0.0, top), stone)
        risers = max(2, math.ceil(top / 0.155))
        rise = top / risers
        for k in range(1, risers):
            root.box((x0, x1), (front - k * spec["treads"], front - (k - 1) * spec["treads"]), (0.0, top - k * rise), stone)
        low, wide = spec["ramp"], spec["ramp_wide"]
        outline = [(low, 0.0), (x0, 0.0), (x0, top)]
        root.closed_loft([[(x, y, z) for x, z in outline] for y in (back - wide, back)], stone)
        edge = back - wide + 0.04
        self.guard_line(root, (low + 0.05, edge), (x0, edge), 0.0, top, rail)
        self.guard_line(root, (x0 + 0.04, front + 0.02), (x0 + 0.04, back - wide + 0.02), top, top, rail)
        self.guard_line(root, (x1 - 0.04, front + 0.02), (x1 - 0.04, back - 0.02), top, top, rail)

    def stoop(self, loc):
        """A landing outside a side door high over the ground, steps down from it, guards on both sides. loc: a along the wall, b outwards."""
        top, stone, rail = self.plan["ground"], self.colours["plinth"], self.colours[RAIL]
        half, deep, tread = 1.3, 1.5, 0.3
        risers = max(2, math.ceil(top / 0.155))
        rise = top / risers
        base = bp.Local(loc.origin, loc.du, loc.dv, 0.0)
        base.box(self.root, (-half, half), (0.0, deep), (0.0, top), stone)
        for k in range(1, risers):
            base.box(self.root, (-half, half), (deep + (k - 1) * tread, deep + k * tread), (0.0, top - k * rise), stone)
        end = deep + (risers - 1) * tread
        for side in (-1, 1):
            a = side * (half - 0.04)
            self.guard_line(self.root, base.point(a, 0.02), base.point(a, deep), top, top, rail)
            self.guard_line(self.root, base.point(a, deep), base.point(a, end - 0.02), top, rise, rail)

    # ----- columns and pediment ------------------------------------------------------------------------------------------
    @staticmethod
    def _round(solids, x, y, rings, colour):
        """A turned solid through [(radius, z)]."""
        loops = [[(x + r * math.cos(2 * math.pi * k / SIDES), y + r * math.sin(2 * math.pi * k / SIDES), z) for k in range(SIDES)] for r, z in rings]
        solids.closed_loft(loops, colour)

    def column(self, x, y, radius, z0, z1):
        """One column from the platform z0 to the beam at z1, cut at each storey's ceiling so that each part goes with its storey."""
        trim = self.colours[TRIM]
        slim = radius * 0.85
        cuts = [self.floor_z(k) + self.ceiling for k in range(self.n)]
        foot, head = z0 + 0.3, z1 - 0.34

        def thickness(z):
            return radius + (slim - radius) * (z - foot) / (head - foot)

        low = self.levels[0]
        low.box((x - radius - 0.1, x + radius + 0.1), (y - radius - 0.1, y + radius + 0.1), (z0, z0 + 0.14), trim)
        self._round(low, x, y, [(radius + 0.08, z0 + 0.14), (radius + 0.08, z0 + 0.22), (radius + 0.02, foot)], trim)
        bottom = foot
        for k, cut in enumerate(cuts):
            top = min(cut, head)
            if top > bottom + 0.01:
                self._round(self.levels[k], x, y, [(thickness(bottom), bottom), (thickness(top), top)], trim)
                bottom = top
        level = next((k for k, cut in enumerate(cuts) if head <= cut + 1e-6), self.n - 1)
        cap = self.levels[level]
        self._round(cap, x, y, [(slim, head), (slim + 0.03, head + 0.06), (radius + 0.07, head + 0.2)], trim)
        cap.box((x - radius - 0.1, x + radius + 0.1), (y - radius - 0.1, y + radius + 0.1), (head + 0.2, z1), trim)

    def build_portico(self):
        """The columns, the beam they carry and the pediment on it."""
        spec = self.plan[K_PORTICO]
        y, radius = spec["y"], spec["radius"]
        beam0, beam1 = spec["beam"]
        for x in spec["columns"]:
            self.column(x, y, radius, self.plan["ground"], beam0)
        level = min(self.n - 1, next(k for k in range(self.n + 1) if beam0 < self.floor_z(k) - 1e-6))
        body = self.levels[level]
        x0, x1 = spec["span"]
        wall, front = -HALF, y - radius - 0.14
        trim = self.colours[TRIM]
        body.box((x0, x1), (front, wall), (beam0, beam1 - 0.14), trim)
        body.box((x0 - 0.14, x1 + 0.14), (front - 0.14, wall), (beam1 - 0.14, beam1), trim)
        mid, apex = (x0 + x1) / 2, spec["apex"]
        body.closed_loft([[(x0, v, beam1), (x1, v, beam1), (mid, v, apex - 0.1)] for v in (front + 0.1, wall)], self.colours["wall"])
        deep = 0.17 / math.cos(math.atan((apex - 0.17 - beam1) / (mid - x0)))
        for end in (x0 - 0.14, x1 + 0.14):
            profile = [(end, beam1), (mid, apex - deep), (mid, apex), (end, beam1 + deep)]
            body.closed_loft([[(x, v, z) for x, z in profile] for v in (front - 0.14, wall)], trim)

    # ----- string course, cornice -----------------------------------------------------------------------------------------
    def _ring_course(self, body, k, rows, out):
        """A band round the outline of storey k over the heights `rows`, `out` proud of the wall."""
        trim = self.colours[TRIM]
        outline = self.outline(k)
        for seg in outline:
            across = tuple(sorted((seg.line + seg.out * (HALF - 0.02), seg.line + seg.out * (HALF + out))))
            if seg.axis == "x":
                body.box(self._course_along_x(seg, outline, out), across, rows, trim)
            else:
                body.box(across, (seg.a + HALF, seg.b - HALF), rows, trim)

    def _course_along_x(self, seg, outline, out):
        """Where the band of a wall along x starts and ends: over an outside corner, short of an inside one."""
        left = any(s.axis == "y" and abs(s.line - seg.a) < 1e-9 and s.a + 1e-9 < seg.line < s.b - 1e-9 for s in outline)
        right = any(s.axis == "y" and abs(s.line - seg.b) < 1e-9 and s.a + 1e-9 < seg.line < s.b - 1e-9 for s in outline)
        start = seg.a + HALF + out if left else seg.a - HALF - out
        end = seg.b - HALF - out if right else seg.b + HALF + out
        first = seg.a + HALF + out if bo.concave(seg, outline, seg.a) else start          # an inside corner
        last = seg.b - HALF - out if bo.concave(seg, outline, seg.b) else end
        return first, last

    def strings(self):
        spec = self.style[K_STRINGS]
        for k in spec["levels"]:
            z = self.floor_z(k)
            self._ring_course(self.levels[k], k, (z - 0.12, z + 0.04), 0.1)
        if spec.get("cornice"):
            z = self.floor_z(self.n)
            body = self.levels[self.n]
            self._ring_course(body, self.n - 1, (z - 0.46, z - 0.28), 0.12)
            self._ring_course(body, self.n - 1, (z - 0.28, z), 0.3)

    # ----- pilasters ---------------------------------------------------------------------------------------------------------
    def pilasters(self):
        """Flat pilasters from the plinth to a cornice under a lower roof, cut at each storey's ceiling so that each part goes with its storey.
        plan["pilasters"] = {"sides": {side: [(u0, u1)]}, "depth", "top": the level whose floor is that roof, "cornice": how far it stands out}."""
        spec = self.plan["pilasters"]
        trim, top = self.colours[TRIM], spec["top"]
        roof = self.floor_z(top)
        cuts = [self.style["plinth"]["height"], *[self.floor_z(k) + self.ceiling for k in range(top)], roof - 0.28]
        for side, spans in spec["sides"].items():
            loc = self._side_face(side)
            for level, (low, high) in enumerate(zip(cuts, cuts[1:])):
                for span in spans:
                    loc.box(self.levels[level], span, (0.0, spec["depth"]), (low, high), trim)
        self._wing_cornice(spec, roof, trim)

    def _wing_cornice(self, spec, roof, trim):
        out = spec["cornice"]
        for side in spec["sides"]:
            seg = next(s for s in self.outline(0) if self.side(s) == side)
            # along x the band runs over the corners; along y it starts at the face of the wall the wing stands against and stops at the back one's
            span = (seg.a - HALF - out, seg.b + HALF + out) if seg.axis == "x" else (seg.a + HALF, seg.b + HALF)
            self._face(seg).box(self.levels[spec["top"]], span, (0.0, out), (roof - 0.28, roof - 0.003), trim)

    # ----- the cupola ---------------------------------------------------------------------------------------------------------
    def cupola(self):
        """A square stone base astride the middle of the hipped roof's ridge, four louvred openings, a small pyramid roof and a finial."""
        spec = self.style["cupola"]
        body = self.levels[self.n]
        x0, x1, y0, y1 = self.footprint(self.n - 1)[0]
        x, y = (x0 + x1) / 2, (y0 + y1) / 2
        ridge = self.floor_z(self.n) + self.style[K_HIP]["eave"] + self.style[K_HIP]["rise"]
        stone, trim, dark = self.colours["wall"], self.colours[TRIM], self.colours["ridge"]

        def square(r, z, colour):
            body.box((x - r, x + r), (y - r, y + r), z, colour)

        base, stage = spec["base"] / 2, spec["stage"] / 2
        square(base, (ridge - 0.7, ridge + 0.55), stone)                  # its foot is under the slates all round
        square(base + 0.1, (ridge + 0.55, ridge + 0.7), trim)
        low, high = ridge + 0.7, ridge + 2.0
        for side_x in (-1, 1):
            for side_y in (-1, 1):
                a, b = sorted((x + side_x * stage, x + side_x * (stage - 0.24)))
                c, d = sorted((y + side_y * stage, y + side_y * (stage - 0.24)))
                body.box((a, b), (c, d), (low, high), stone)
        square(stage - 0.17, (low, high), dark)                           # the dark behind the louvres
        self._louvres(body, (x, y), stage, (low, high), trim)
        square(stage + 0.02, (high - 0.2, high), stone)
        square(stage + 0.14, (high, high + 0.16), trim)
        eave, apex = stage + 0.08, high + 1.25
        loops = [[(x + sx * r, y + sy * r, z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                 for r, z in ((eave, high + 0.16), (0.04, apex))]
        body.closed_loft(loops, self.colours["roof"])
        self._round(body, x, y, [(0.035, apex - 0.1), (0.035, apex + 0.25), (0.13, apex + 0.36), (0.13, apex + 0.46), (0.02, apex + 0.58),
                                 (0.012, apex + 0.95)], self.colours["hardware"])

    @staticmethod
    def _louvres(body, middle, stage, rows, colour):
        """Slats that fall outwards across each of the four openings, their ends in the corner posts."""
        x, y = middle
        half = stage - 0.23
        for axis, way in ((0, -1), (0, 1), (1, -1), (1, 1)):
            z = rows[0] + 0.08
            while z + 0.14 < rows[1] - 0.2:
                rings = []
                for u in (-half, half):
                    pts = [(stage - 0.18, z + 0.1), (stage - 0.03, z), (stage - 0.03, z + 0.035), (stage - 0.18, z + 0.135)]
                    rings.append([(x + u, y + way * v, h) if axis == 0 else (x + way * v, y + u, h) for v, h in pts])
                body.closed_loft(rings, colour)
                z += 0.19

    # ----- the hipped roof -----------------------------------------------------------------------------------------------
    def hip_roof(self):
        """Four slopes of slate over the top storey's rectangle, with a fascia, a soffit and capped ridge and hips."""
        spec = self.style[K_HIP]
        body = self.levels[self.n]
        x0, x1, y0, y1 = self.footprint(self.n - 1)[0]
        over = spec["over"] + HALF
        x0, x1, y0, y1 = x0 - over, x1 + over, y0 - over, y1 + over
        z = self.floor_z(self.n)
        eave, ridge = z + spec["eave"], z + spec["eave"] + spec["rise"]
        half = (y1 - y0) / 2
        mid = y0 + half
        slate = self.colours["roof"]
        low = body._verts([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)])
        rim = body._verts([(x0, y0, eave), (x1, y0, eave), (x1, y1, eave), (x0, y1, eave)])
        top = body._verts([(x0 + half, mid, ridge), (x1 - half, mid, ridge)])
        west, east = top, top + 1
        body._face((low + 3, low + 2, low + 1, low), self.colours[TRIM])
        for k in range(4):
            m = (k + 1) % 4
            body._face((low + k, low + m, rim + m, rim + k), self.colours[TRIM])
        body._face((rim, rim + 1, east, west), slate)
        body._face((rim + 2, rim + 3, west, east), slate)
        body._face((rim + 1, rim + 2, east), slate)
        body._face((rim + 3, rim, west), slate)
        lead = self.colours["ridge"]
        verts = body.verts
        for a, b in ((west, east), (rim, west), (rim + 3, west), (rim + 1, east), (rim + 2, east)):
            self._bar(body, verts[a], verts[b], 0.09, lead)

    @staticmethod
    def _bar(body, a, b, r, colour):
        """A square bar from a to b: a ridge or hip capping."""
        dx, dy = b[0] - a[0], b[1] - a[1]
        length = math.hypot(dx, dy)
        sx, sy = -dy / length * r, dx / length * r
        body.closed_loft([[(p[0] - sx, p[1] - sy, p[2] - 0.02), (p[0] + sx, p[1] + sy, p[2] - 0.02), (p[0], p[1], p[2] + r)] for p in (a, b)], colour)

    # ----- open floors ----------------------------------------------------------------------------------------------------
    def open_edges(self):
        rail = self.colours[RAIL]
        for level, lines in self.plan.get("guards", {}).items():
            for start, end in lines:
                z = self.floor_z(level)
                self.guard_line(self.levels[level], start, end, z, z, rail)
        for level, strips in self.plan.get("liners", {}).items():
            z = self.floor_z(level)
            rows = (z - (self.rise - self.ceiling), z)
            for axis, line, along, side, kind in strips:
                across = tuple(sorted((line, line + side * 0.075)))
                x, y = (along, across) if axis == "x" else (across, along)
                self.levels[level].box(x, y, rows, self.style["inside"][kind])

    def hatch(self):
        """A ladder up a wall to a hatch in the ceiling: the way into a closed attic."""
        spec = self.plan["hatch"]
        k = spec["level"]
        body = self.levels[k]
        x, y = spec["at"]                       # the foot of the ladder, on the face of a wall that faces -y
        z = self.floor_z(k)
        top = z + self.ceiling
        steel = self.colours["hardware"]
        for side in (-0.22, 0.22):
            body.box((x + side - 0.02, x + side + 0.02), (y - 0.14, y - 0.1), (z, top - 0.004), steel)        # under the frame's top: two tops in one place flicker
            for h in (0.4, 1.6, 2.6):
                body.box((x + side - 0.015, x + side + 0.015), (y - 0.1, y), (z + h, z + h + 0.03), steel)
        for i in range(1, 10):
            body.box((x - 0.2, x + 0.2), (y - 0.13, y - 0.11), (z + 0.28 * i, z + 0.28 * i + 0.025), steel)
        body.box((x - 0.42, x + 0.42), (y - 0.85, y - 0.01), (top - 0.025, top), self.colours[FRAME])
        body.box((x - 0.36, x + 0.36), (y - 0.79, y - 0.07), (top - 0.033, top - 0.025), self.colours["door"])

    def extras(self):
        """Whatever of the pieces above the plan and style ask for."""
        if self.theatre_spec():
            self.rows()
        if K_PORTICO in self.plan:
            self.build_portico()
        if K_STRINGS in self.style:
            self.strings()
        if "niches" in self.plan:
            self.niches()
        if "pilasters" in self.plan:
            self.pilasters()
        if "cupola" in self.style:
            self.cupola()
        self.open_edges()
        if "hatch" in self.plan:
            self.hatch()
