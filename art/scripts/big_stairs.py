"""The stairs of a walk-through building (a mixin of big_building.Building).

A stair is {"name", "hall": (x0, x1, y0, y1) on the walls' centre lines, "climb": "+x" | "-x" | "+y" | "-y", "first": the coordinate of the first
riser along the climb, "roof": bool, "width": a flight's width}. The first flight climbs away from the hall's entry side, a half landing lies against
the far wall and the second flight comes back. Everything is worked out in the stair's own axes (u across the hall, v along the climb) and turned
into the plan's. The second flight goes into the node of the storey it arrives at, so that it is hidden with it.
"""

import big_parts as bp

K_STAIR, K_STAIRS = "stair", "stairs"
FLIGHT = 1.45                # a flight's width, unless the stair says otherwise
# climb -> (the plan direction of u, of v): quarter turns, so that no solid is turned inside out
CLIMB = {"+y": ((1, 0), (0, 1)), "-x": ((0, 1), (-1, 0)), "+x": ((0, -1), (1, 0)), "-y": ((-1, 0), (0, -1))}


class Frame:
    """A stair's hall in its own axes."""

    def __init__(self, spec):
        self.spec = spec
        self.du, self.dv = CLIMB[spec["climb"]]
        x0, x1, y0, y1 = spec["hall"]
        corners = [self.local(x, y) for x in (x0, x1) for y in (y0, y1)]
        self.u0, self.u1 = min(c[0] for c in corners), max(c[0] for c in corners)
        self.entry, self.back = min(c[1] for c in corners), max(c[1] for c in corners)
        self.first = self.local(spec["first"] if self.dv[0] else 0.0, spec["first"] if self.dv[1] else 0.0)[1]
        self.width = spec.get("width", FLIGHT)

    def local(self, x, y):
        return x * self.du[0] + y * self.du[1], x * self.dv[0] + y * self.dv[1]

    def plan(self, u, v):
        return u * self.du[0] + v * self.dv[0], u * self.du[1] + v * self.dv[1]

    def rect(self, u, v):
        """The plan ranges (x, y) of the ranges u and v."""
        (x0, y0), (x1, y1) = self.plan(u[0], v[0]), self.plan(u[1], v[1])
        return tuple(sorted((x0, x1))), tuple(sorted((y0, y1)))

    def turn(self, target, soup):
        """Add to `target` a soup built in the stair's axes."""
        base = len(target.verts)
        target.verts.extend((*self.plan(u, v), z) for u, v, z in soup.verts)
        target.faces.extend(tuple(i + base for i in face) for face in soup.faces)
        target.colours.extend(soup.colours)


class Stairs:
    """What Building needs to know about its stairs. Uses the building's plan, style, colours, levels, steps and floor_z."""

    def frames(self):
        return [Frame(s) for s in self.plan[K_STAIRS]]

    def stair_at(self, x, y):
        return next(f for f in self.frames() if f.spec["hall"][0] < x < f.spec["hall"][1] and f.spec["hall"][2] < y < f.spec["hall"][3])

    def flight_up(self, stair, k):
        """Whether the stair has flights starting on storey k."""
        return 0 <= k < self.n - 1 or (k == self.n - 1 and stair["roof"])

    def edge_thickness(self, frame, u=None, v=None):
        """The thickness of the hall's wall on the line u (or v): an outside wall's if any storey's outline runs there."""
        x, y = frame.plan(u if u is not None else (frame.u0 + frame.u1) / 2, v if v is not None else (frame.entry + frame.back) / 2)
        return self.outer_thickness if self.on_outline(x, y) else self.inner_thickness

    def hall(self, frame):
        """The clear width of a stair hall: (u0, u1), and the face of the wall behind the half landing."""
        u0 = frame.u0 + self.edge_thickness(frame, u=frame.u0) / 2
        u1 = frame.u1 - self.edge_thickness(frame, u=frame.u1) / 2
        return u0, u1, frame.back - self.edge_thickness(frame, v=frame.back) / 2

    def stair(self, k, frame):
        """The flights that start on storey k and the guard on its floor's open edge."""
        u0, u1, back = self.hall(frame)
        first, z, width = frame.first, self.floor_z(k), frame.width
        up = self.flight_up(frame.spec, k)
        if up:
            here, above = bp.Solids(), bp.Solids()
            solid = self.style.get("stair_guard") == "solid"
            bp.stair(here, above, u0, u1, first, z, back, width, self.colours, self.risers, solid, self.step_size)
            frame.turn(self.steps[k], here)
            frame.turn(self.steps[k + 1], above)
        if k:
            guard_from = u0 + width if up else u0
            if k == self.n:
                guard_from = frame.u0 + self.outer_thickness / 2
            soup = bp.Solids()
            bp.guard(soup, guard_from, u1 - width, first, z, self.colours, self.style.get("stair_guard") == "solid")
            frame.turn(self.steps[k], soup)

    def stair_liners(self, k, height, outline):
        """Beside the flights no floor closes the slab's depth: the hall's inner walls run on up through it, to their centre lines."""
        for frame in self.frames():
            if not self.flight_up(frame.spec, k - 1):
                continue
            _, _, back = self.hall(frame)
            half = self.inner_thickness / 2
            soup = bp.Solids()
            colour = self.style["inside"][K_STAIR]
            for u, strip in ((frame.u0, (frame.u0, frame.u0 + half)), (frame.u1, (frame.u1 - half, frame.u1))):
                if not self.on_outline(*frame.plan(u, frame.first), outline):
                    soup.box(strip, (frame.first, back), height, colour)
            if not self.on_outline(*frame.plan((frame.u0 + frame.u1) / 2, frame.back), outline):
                soup.box((frame.u0 + half, frame.u1 - half), (frame.back - half, frame.back), height, colour)
            frame.turn(self.levels[k], soup)

    def stair_slot(self, name, k, frame):
        x, y = frame.rect((frame.u0, frame.u1), (frame.first - 1.2, frame.first))
        wide = (x, y) if frame.dv[0] == 0 else (y, x)
        size = [wide[0][1] - wide[0][0] - self.inner_thickness, 1.2]
        if frame.dv[0]:
            size.reverse()
        self._slot(name, (sum(x) / 2, sum(y) / 2, self.floor_z(k)), (*size, self.ceiling))
