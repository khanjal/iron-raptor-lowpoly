"""A raked lecture theatre in a walk-through building (a mixin of big_building.Building), in a wing whose floor is dug into the ground.

plan["theatre"] = {"rect": (x0, x1, y0, y1) on the walls' centre lines, its back wall (the doors) on y0 and its front on y1;
  "rows": how many, "row": a row's depth, "step": how much lower each row is (the front floor is rows * step under floor 1), "first": the plan y
  where row 1 ends and row 2 starts is first + row, "aisle": a side aisle's width, "ramp": (y at which the aisle starts to fall, its end),
  "exit_y": the middle of the door in each side wall down at the front floor}
The rows are bare platforms; the aisles are ramps of 1 in 8. A door down there is the opening ("sunk", leaf, u, way, hinge, sign): it leaves the
building into a sunk landing with four steps up to the ground and a guard round it. The pit's walls and the wells belong to the root, the rows,
aisles and front floor to the first storey.
"""

import big_parts as bp
import big_outline as bo

K_THEATRE = "theatre"
BOTTOM = -0.9                 # under the front floor; nothing may reach below -1 (the walk test counts from there)
WALL = 0.3
WELL_WIDE = 1.6
WELL_WALL = 0.2
CURB = 0.1
TREAD = 0.3
WELL_STEPS = 4


class Theatre:
    """Uses the building's plan, style, colours, root, levels and floor_z."""

    def theatre_spec(self):
        return self.plan.get(K_THEATRE)

    def sunk_drop(self):
        t = self.theatre_spec()
        return t["rows"] * t["step"]

    def pit(self):
        t = self.theatre_spec()
        return [t["rect"]] if t else []

    def _theatre_wall_paint(self):
        inside = self.style["inside"][K_THEATRE]
        outside = self.colours["plinth"]
        x0, x1, y0, y1 = self.theatre_spec()["rect"]

        def paint(normal, centre):
            x, y = centre[0] + normal[0] * 0.05, centre[1] + normal[1] * 0.05
            return inside if x0 + 0.1 < x < x1 - 0.1 and y0 < y < y1 - 0.1 else outside
        return paint

    def pit_walls(self):
        """The walls of the dug-in wing below floor 1, broken at the two doors down there."""
        t = self.theatre_spec()
        x0, x1, y0, y1 = t["rect"]
        top = self.floor_z(0)
        front = top - self.sunk_drop()
        half = WALL / 2
        paint = self._theatre_wall_paint()
        gap = (bp.LEAF_W + 2 * bp.GAP) / 2 + bp.LINING
        for x in (x0, x1):
            across = (x - half, x + half)
            a, b = t["exit_y"] - gap, t["exit_y"] + gap
            self.root.box(across, (y0 - half, a), (BOTTOM, top), paint)          # from the block's back face on
            self.root.box(across, (b, y1 - half), (BOTTOM, top), paint)
            self.root.box(across, (a, b), (BOTTOM, front), paint)
        self.root.box((x0 - half, x1 + half), (y1 - half, y1 + half), (BOTTOM, top), paint)

    # ----- the floor ------------------------------------------------------------------------------------------------
    def _row_paint(self):
        def paint(normal, _centre):
            return self.colours["row"] if normal[2] > 0.5 else self.colours["riser"]
        return paint

    def rows(self):
        """The platforms, the two aisle ramps and the flat floor at the front."""
        t = self.theatre_spec()
        x0, x1, y0, y1 = t["rect"]
        half = WALL / 2
        inner = (x0 + half, x1 - half)
        body = self.levels[0]
        top, step, depth, first = self.floor_z(0), t["step"], t["row"], t["first"]
        wide = t["aisle"]
        middle = (inner[0] + wide, inner[1] - wide)
        start = y0
        for k in range(t["rows"]):
            end = first + (k + 1) * depth
            z = top - k * step
            body.box(middle, (start, end), (BOTTOM, z), self._row_paint())
            body.box(middle, (end - 0.06, end), (z, z + 0.012), self.colours["nosing"])
            start = end
        front = top - self.sunk_drop()
        fall, foot = t["ramp"]
        outline = [(y0, BOTTOM), (foot, BOTTOM), (foot, front), (fall, top), (y0, top)]
        for a, b in ((inner[0], middle[0]), (middle[1], inner[1])):
            body.extrude_x(outline, a, b, self.colours["aisle"])
        body.box(inner, (foot, y1 - half), (BOTTOM, front), self.colours["stage"])

    # ----- the wells outside the two front doors ------------------------------------------------------------------------
    def well(self, seg, u):
        """A sunk landing outside a front door, four steps up to the ground and a guard round it."""
        out = seg.out                                                            # the plan's x direction the door leads to
        face = seg.line + out * WALL / 2
        floor = self.floor_z(0) - self.sunk_drop()
        stone, rail = self.colours["plinth"], self.colours["rail"]
        y_a, y_b = u - 1.0, u + 1.1
        steps_from = y_a - (WELL_STEPS - 1) * TREAD
        x = tuple(sorted((face, face + out * WELL_WIDE)))
        far = tuple(sorted((face + out * WELL_WIDE, face + out * (WELL_WIDE + WELL_WALL))))
        root = self.root
        root.box(x, (steps_from, y_b), (BOTTOM, floor), stone)
        rise = -floor / WELL_STEPS
        for k in range(1, WELL_STEPS):
            root.box(x, (y_a - k * TREAD, y_a - (k - 1) * TREAD), (floor, floor + k * rise), stone)
        root.box(far, (steps_from, y_b + WELL_WALL), (BOTTOM, CURB), stone)
        root.box(x, (y_b, y_b + WELL_WALL), (BOTTOM, CURB), stone)
        mid_x = (far[0] + far[1]) / 2
        self.guard_line(root, (mid_x, steps_from + 0.03), (mid_x, y_b + WELL_WALL / 2), CURB, CURB, rail)
        end_x = face + out * 0.05
        self.guard_line(root, (end_x, y_b + WELL_WALL / 2), (mid_x, y_b + WELL_WALL / 2), CURB, CURB, rail)

    def theatre_slots(self, k):
        """The theatre's two places: the flat floor at the front and the level behind the last row."""
        t = self.theatre_spec()
        x0, x1, y0, y1 = t["rect"]
        half = WALL / 2
        foot = t["ramp"][1]
        front = self.floor_z(k) - self.sunk_drop()
        wide = x1 - x0 - WALL
        self._slot("Theatre", ((x0 + x1) / 2, (foot + y1 - half) / 2, front), (wide, y1 - half - foot, self.ceiling))
        self._slot("TheatreSeats", ((x0 + x1) / 2, (y0 + t["first"] + t["row"]) / 2, self.floor_z(k)), (wide - 2 * t["aisle"], 0.9, self.ceiling))

    def footing_rects(self):
        """The first storey's footing: none under the dug-in wing."""
        area = self.footprint(0)
        return bo.difference(area, self.pit()) if self.pit() else area

    def in_pit_wall(self, seg):
        """Whether a stretch of outline is a wall of the dug-in wing."""
        return bool(self.pit()) and bo.covered(seg, bo.boundary(self.pit()))
