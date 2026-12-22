"""The doors of a tower's ground floor (a mixin used with big_curtain.CurtainBuilding): a revolving door in a drum, and a sliding panel door on the outside
of a loading dock.

  ("revolving", u, width, height)   in a glass side: a drum of the opening's width, curved glass either side, four leaves round a post
  ("dock", u, width, height)        in a stone side: one steel leaf that slides along the outside of the wall on a rail, towards u's larger end
"""

import math

import big_parts as bp
from big_building import OUTER
from big_curtain import CurtainBuilding

K_GLASS, K_FRAME, K_HARDWARE = "glass", "frame", "hardware"
ARC = math.radians(50)          # how far each curved side of the drum reaches either way of the wall's line
SEGMENTS = 4
LEAF_TOP = 2.28
SPIN = 360.0
DOCK_LAP = 0.08                 # how far the dock's leaf laps over the wall round its opening
DOCK_PANELS = 6


class TowerDoors:
    """Uses the building's style, colours, levels, fit, moving parts and floor_z."""

    def special(self, k, seg, opening):
        if opening[0] == "revolving":
            self._revolving(k, seg, opening)
        else:
            self._dock(k, seg, opening)

    def _revolving(self, k, seg, opening):
        _, u, width, height = opening
        radius = width / 2
        z = self.floor_z(k)
        body = self.fit[k]
        out = (0, seg.out) if seg.axis == "x" else (seg.out, 0)
        along = (1, 0) if seg.axis == "x" else (0, 1)
        line = seg.line + seg.out * -0.144
        centre = (u, line) if seg.axis == "x" else (line, u)
        loc = bp.Local(centre, along, out, z)
        frame, glass = self.colours[K_FRAME], self.colours[K_GLASS]

        def turned(r, angle, rows):
            return loc.at(r * math.cos(angle), r * math.sin(angle), rows)

        def arc_piece(a0, a1, r0, r1, rows, colour):
            ends = [[turned(r0, a, rows[0]), turned(r1, a, rows[0]), turned(r1, a, rows[1]), turned(r0, a, rows[1])] for a in (a0, a1)]
            body.closed_loft(ends, colour)

        for side in (0.0, math.pi):                                     # the two curved sides
            start = side - ARC
            step = 2 * ARC / SEGMENTS
            for i in range(SEGMENTS):
                a0, a1 = start + i * step, start + (i + 1) * step
                arc_piece(a0, a1, radius - 0.022, radius - 0.01, (0.04, height - 0.2), glass)
                arc_piece(a0, a1, radius - 0.04, radius + 0.01, (0.0, 0.05), frame)
            for i in range(SEGMENTS + 1):
                a = start + i * step
                thick = 0.03 if i in (0, SEGMENTS) else 0.012
                spread = thick / radius
                arc_piece(a - spread, a + spread, radius - 0.04, radius + 0.015, (0.0, height - 0.19), frame)
        # the drum's roof, a disc with a fascia
        rings = [[turned(radius + 0.03, 2 * math.pi * i / 16, rows) for i in range(16)] for rows in (height - 0.2, height)]
        body.closed_loft(rings, frame)
        self._leaves4(k, loc, radius, z)

    def _leaves4(self, k, loc, radius, z):
        """The four leaves and their post: one part that turns about the drum's middle."""
        x, y = loc.origin
        soup = self.part_soup("RevolvingDoor", (x, y, z), "spin", "z", SPIN, k)
        frame, glass = self.colours[K_FRAME], self.colours[K_GLASS]
        rings = [[loc.at(0.05 * math.cos(math.pi * i / 4), 0.05 * math.sin(math.pi * i / 4), h) for i in range(8)] for h in (bp.UNDER, LEAF_TOP)]
        soup.closed_loft(rings, frame)
        reach = (radius - 0.04) * math.cos(ARC / SEGMENTS) - 0.015          # inside the flat pieces of the curved sides
        for quarter in range(4):
            angle = math.pi / 4 + quarter * math.pi / 2
            du = (math.cos(angle), math.sin(angle))
            leaf = bp.Local((x, y), du, (-du[1], du[0]), z)
            leaf.ring(soup, (0.03, reach, bp.UNDER, LEAF_TOP - 0.03), (0.09, reach - 0.06, 0.18, LEAF_TOP - 0.11), (-0.02, 0.02), frame)
            leaf.box(soup, (0.08, reach - 0.05), (-0.005, 0.005), (0.17, LEAF_TOP - 0.1), glass)
            leaf.box(soup, (reach * 0.45, reach * 0.75), (0.02, 0.055), (1.0, 1.04), self.colours[K_HARDWARE])

    def _dock(self, k, seg, opening):
        """A steel panel door that slides sideways on a rail along the outside of the dock's stone, lapping the opening all round. It stands 4 mm off the
        wall and stays under the ceiling's cut, open or shut."""
        _, u, width, height = opening
        z = self.floor_z(k)
        along = (1, 0) if seg.axis == "x" else (0, 1)
        out = (0, seg.out) if seg.axis == "x" else (seg.out, 0)
        origin = (u, seg.line + seg.out * OUTER / 2) if seg.axis == "x" else (seg.line + seg.out * OUTER / 2, u)
        loc = bp.Local(origin, along, out, z)
        half = width / 2 + DOCK_LAP
        travel = width + 2 * DOCK_LAP
        x, y = loc.point(0.0, 0.03)
        soup = self.part_soup("DockDoor", (x, y, z), "slide", "x" if along[0] else "y", travel, k)
        steel, dark = self.colours[K_HARDWARE], self.colours[K_FRAME]
        top = height + DOCK_LAP
        seams = [-half + 2 * half * i / DOCK_PANELS for i in range(1, DOCK_PANELS)]

        def paint(normal, centre):
            a = (centre[0] - origin[0]) * along[0] + (centre[1] - origin[1]) * along[1]
            return dark if any(abs(a - s) < 0.012 for s in seams) else steel

        (x0, y0), (x1, y1) = loc.point(-half, 0.004), loc.point(half, 0.05)
        edges = [s + d for s in seams for d in (-0.012, 0.012)]
        cuts = ([origin[0] + e for e in edges], (), ()) if along[0] else ((), [origin[1] + e for e in edges], ())
        soup.box(tuple(sorted((x0, x1))), tuple(sorted((y0, y1))), (z + bp.UNDER, z + top), paint, cuts=cuts)
        loc.box(soup, (-half + 0.14, -half + 0.2), (0.048, 0.09), (0.95, 1.3), dark)          # the pull
        for a in (-half + 0.3, half - 0.36):                                                  # the hangers, over the front of the rail
            loc.box(soup, (a, a + 0.06), (0.048, 0.062), (top - 0.12, top + 0.105), dark)
            loc.box(soup, (a + 0.005, a + 0.055), (0.02, 0.058), (top + 0.087, top + 0.1), dark)
        loc.box(self.fit[k], (-half - 0.08, half + travel + 0.08), (0.0, 0.042), (top + 0.02, top + 0.086), dark)    # the rail


class TowerBuilding(TowerDoors, CurtainBuilding):
    """A curtain walled building with these doors."""
