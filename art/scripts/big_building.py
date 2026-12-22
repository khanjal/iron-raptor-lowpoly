"""A walk-through building made from two inputs: a PLAN (storeys, rooms, walls, openings, stairs, lift) and a STYLE (colours by role, window unit,
entrance, piers, band courses, roof). A building's own script holds one of each (school_wing.py).

The plan's x and y are wall centre lines; the model is shifted so that the plan's middle is the origin. The GLB has a node for each storey and one
for the roof under the root (foundation, plinth, steps): everything cuts at the ceiling plane, so hiding a storey and all above it opens the rooms
below. Doors, landing doors and the lift car are moving parts, children of their storey; rooms are slots.

The plan:
  size      (width, depth) of the outside walls' centre lines
  ground    the first floor's height
  storeys   the floor plans from the bottom up, as keys of `floors`; a storey can be repeated or left out
  floors    key -> {"rooms": [(name, kind, x0, x1, y0, y1)], "walls": [(axis, line, u0, u1, openings)], "outer": {side: openings}}
            ("{n}" in a room's name is the storey's number, from 1)
  stairs    [{"name", "x0", "x1", "y": (corridor wall line, first riser), "roof": bool}], halls against the back wall
  lift      {"shaft": (x0, x1, y0, y1), "door": u}, its doors on the shaft's west side; or None
  roof      {"units": [(x, y)], "scuppers": [x], "door": (leaf, x, hinge), "slot": (x, y)}
An opening is ("window" or "bay", u, width, sill, height), ("glazed", u, width, sill, height, way), ("door", leaf, u, way, hinge, sign),
("double", leaf, u, way, sign), ("entrance", u) or ("lift", u). u runs along the wall; way is +1 when a door opens towards +y (a wall along x) or +x
(a wall along y); hinge is -1 at the low end of u; sign is the side (+1, -1 or 0) that carries an exit sign. A bay is a window with piers beside it.
"""

import bpy
from mathutils import Vector

import common
import props_lib
import big_parts as bp
from props_lib import Prop

# names used over and over in the plan and the style
K_DEPTH = "depth"
K_DOUBLE = "double"
K_ENTRANCE = "entrance"
K_FRAME = "frame"
K_GROUND = "ground"
K_HEIGHT = "height"
K_INSIDE = "inside"
K_LIMIT = "limit"
K_OUTER = "outer"
K_PARENT = "parent"
K_PIVOT = "pivot"
K_PLINTH = "plinth"
K_SOLIDS = "solids"
K_STAIR = "stair"
K_STAIRS = "stairs"
K_WIDTH = "width"
K_WINDOW = "window"

OUTER = 0.30                 # the outside walls
INNER = 0.15
CEILING = 2.9                # floor to ceiling
STOREY = 2 * bp.RISERS * bp.RISER
FOUNDATION = 0.3             # how far the foundation reaches under the ground
STEP_OUT = 0.03              # the plinth stands this far proud of the wall
FLIGHT = 1.45                # a flight's width
LIFT_DOOR = (0.9, 2.1)
LIFT_PANEL = 0.47
CAR_GAP = 0.025              # between the landing's sill and the car's floor
SIDES = ("front", "back", "west", "east")
ALONG = {"x": ((1, 0), (0, 1)), "y": ((0, 1), (1, 0))}        # a wall's axis -> (the unit along it, the unit across it)


def at(axis, line, u, v=0.0):
    """The plan point u along a wall on `line`, v across it."""
    return (u, line + v) if axis == "x" else (line + v, u)


def overlaps(a, b):
    return a[0] < b[1] and b[0] < a[1]


class Building(Prop):
    def __init__(self, name, plan, style):
        super().__init__(name)
        self.plan, self.style = plan, style
        self.colours = style["colours"]
        self.width, self.depth = plan["size"]
        self.n = len(plan["storeys"])
        self.root = bp.Solids()
        self.levels = [bp.Solids() for _ in range(self.n + 1)]               # the storeys and, last, the roof
        self.moving = {}             # role -> {"solids", "pivot", "kind", "axis", "limit", "parent"}
        self._counts = {}

    # ----- the plan ------------------------------------------------------------------------------------------------
    def floor_z(self, k):
        return self.plan[K_GROUND] + k * STOREY

    def plan_of(self, k):
        return self.plan["floors"][self.plan["storeys"][min(k, self.n - 1)]]

    def rooms(self, k):
        return [(name.format(n=min(k, self.n - 1) + 1), kind, x0, x1, y0, y1) for name, kind, x0, x1, y0, y1 in self.plan_of(k)["rooms"]]

    def room_at(self, k, x, y):
        for room in self.rooms(k):
            _, _, x0, x1, y0, y1 = room
            if x0 < x < x1 and y0 < y < y1:
                return room
        return None

    def flight_up(self, stair, k):
        """Whether the stair has flights starting on storey k."""
        return 0 <= k < self.n - 1 or (k == self.n - 1 and stair["roof"])

    def hall(self, stair):
        """The clear width of a stair hall."""
        x0 = stair["x0"] + (OUTER if stair["x0"] <= 0 else INNER) / 2
        x1 = stair["x1"] - (OUTER if stair["x1"] >= self.width else INNER) / 2
        return x0, x1

    # ----- painting ------------------------------------------------------------------------------------------------
    def _wall_paint(self, k, base, dado):
        """The colour of a wall's face: the room it looks into, or the outside. base is the floor the dado is measured from."""
        style = self.style

        def paint(normal, centre):
            room = self._faced(k, normal, centre)
            if room is None:
                return self.colours["wall"]
            kind = room[1]
            if dado and kind in style["dado"] and centre[2] < base + style["dado_height"]:
                return style["dado"][kind]
            return style[K_INSIDE][kind]
        return paint

    def _faced(self, k, normal, centre):
        """The room a face looks into, or None. A face whose middle is in line with a partition looks to either side of it."""
        x, y = centre[0] + normal[0] * 0.05, centre[1] + normal[1] * 0.05
        half = OUTER / 2
        inside = half < x < self.width - half and half < y < self.depth - half        # not in an outside wall: its reveals stay brick
        for step in (0.0, 0.12, -0.12) if inside else (0.0,):
            room = self.room_at(k, x - normal[1] * step, y + normal[0] * step)
            if room:
                return room
        return None

    # ----- walls ---------------------------------------------------------------------------------------------------
    def _finishes(self, k, run, u, dado):
        """What each face of a wall shows at u along it: the colours and dados of the rooms on both sides."""
        axis, line, thick = run
        out = []
        for v in (-thick / 2 - 0.05, thick / 2 + 0.05):
            room = self.room_at(k, *at(axis, line, u, v))
            kind = room[1] if room else None
            out.append((self.style[K_INSIDE].get(kind), self.style["dado"].get(kind) if dado else None))
        return out

    def _colour_changes(self, k, run, span, dado):
        """Where along a wall the rooms beside it change what a face shows, so that the faces are cut there."""
        part = slice(2, 4) if run[0] == "x" else slice(4, 6)
        edges = {e for room in self.rooms(k) for e in room[part] if span[0] < e < span[1]}
        return [e for e in edges if self._finishes(k, run, e - 0.1, dado) != self._finishes(k, run, e + 0.1, dado)]

    def _banded(self, k, run, along, cuts_u):
        """Whether a face of the stretch along = (u0, u1) of a wall has a dado."""
        u0, u1 = along
        samples = [u0 + 0.01, (u0 + u1) / 2, u1 - 0.01, *[c + 0.1 for c in cuts_u if u0 < c < u1 - 0.1]]
        return any(colour for u in samples for _, colour in self._finishes(k, run, u, True))

    def _wall(self, soup, k, run, span, z, holes, dado=True):
        """A wall on run = (axis, line, thickness) over span along it and z, left open at holes [(u0, u1, z0, z1)]."""
        axis, line, thick = run
        cuts_u = self._colour_changes(k, run, span, dado)
        paint = self._wall_paint(k, z[0], dado)
        half = thick / 2
        for u0, u1, z0, z1 in self._pieces(span, z, holes):
            if u1 - u0 < 1e-4 or z1 - z0 < 1e-4:
                continue
            (x0, y0), (x1, y1) = at(axis, line, u0, -half), at(axis, line, u1, half)
            cuts_z = [z[0] + self.style["dado_height"]] if dado and self._banded(k, run, (u0, u1), cuts_u) else []
            cuts = (cuts_u, (), cuts_z) if axis == "x" else ((), cuts_u, cuts_z)
            soup.box((x0, x1), (y0, y1), (z0, z1), paint, cuts=cuts)

    @staticmethod
    def _layers(span, z, holes):
        """(low, high, stretches of wall) from hole edge to hole edge."""
        levels = sorted({z[0], z[1], *[h for hole in holes for h in hole[2:] if z[0] < h < z[1]]})
        for low, high in zip(levels, levels[1:]):
            solid, start = [], span[0]
            for u0, u1, z0, z1 in sorted(holes):
                if z0 < high - 1e-6 and z1 > low + 1e-6:
                    solid.append((start, u0))
                    start = u1
            solid.append((start, span[1]))
            yield low, high, solid

    def _pieces(self, span, z, holes):
        """The boxes of a wall round its holes, layer by layer, so that what runs over several openings stays one box."""
        out, open_at = [], {}
        for low, high, solid in self._layers(span, z, holes):
            for piece in solid:
                if piece in open_at and abs(out[open_at[piece]][3] - low) < 1e-6:
                    out[open_at[piece]][3] = high
                else:
                    open_at[piece] = len(out)
                    out.append([*piece, low, high])
        return out

    def _ends(self, floor, axis, line, u0, u1):
        """An inside wall stops at the face of the wall it meets: the outside walls, walls that pass through, and at corners walls along x."""
        limit = self.width if axis == "x" else self.depth
        out = []
        for end, way in ((u0, 1), (u1, -1)):
            if end <= 0 or end >= limit:
                out.append(end + way * OUTER / 2)
                continue
            out.append(end + way * self._trim(floor, axis, line, end) * INNER / 2)
        return out

    @staticmethod
    def _trim(floor, axis, line, end):
        """+1 to stop short at this end, -1 to run on to the far face of a corner."""
        for other, at_line, a, b, _ in floor["walls"]:
            if other == axis or abs(at_line - end) > 1e-6 or not a - 1e-6 <= line <= b + 1e-6:
                continue
            if a + 1e-6 < line < b - 1e-6 or axis == "y":
                return 1
            return -1
        return 0

    def _hole(self, opening, z):
        """(u0, u1, z0, z1) of the rough opening in the wall."""
        kind = opening[0]
        if kind in (K_WINDOW, "bay", "glazed"):
            u, w, sill, h = opening[1:5]
            return u - w / 2, u + w / 2, z + sill, z + sill + h
        if kind in ("door", K_DOUBLE):
            u = opening[2]
            clear = self._clear(kind)
            return u - clear / 2 - bp.LINING, u + clear / 2 + bp.LINING, z, z + bp.LEAF_H + bp.HEAD_GAP + bp.LINING
        if kind == K_ENTRANCE:
            spec = self.style[K_ENTRANCE]
            return opening[1] - spec["opening"] / 2, opening[1] + spec["opening"] / 2, z, z + spec[K_HEIGHT]
        w, h = LIFT_DOOR
        return opening[1] - w / 2 - bp.LINING, opening[1] + w / 2 + bp.LINING, z, z + h + bp.LINING

    @staticmethod
    def _clear(kind):
        return (2 if kind == K_DOUBLE else 1) * (bp.LEAF_W + bp.GAP) + bp.GAP

    def outer_run(self, side):
        """(axis, line, span along it, the outward unit) of an outside wall; front and back run over the corners."""
        half = OUTER / 2
        along = {"front": ("x", 0.0, -1), "back": ("x", self.depth, 1), "west": ("y", 0.0, -1), "east": ("y", self.width, 1)}
        axis, line, out = along[side]
        if axis == "x":
            return axis, line, (-half, self.width + half), (0, out)
        return axis, line, (half, self.depth - half), (out, 0)

    # ----- names ---------------------------------------------------------------------------------------------------
    def role(self, stem):
        """A node name nobody else has: stem, stem_2, ..."""
        self._counts[stem] = self._counts.get(stem, 0) + 1
        return stem if self._counts[stem] == 1 else f"{stem}_{self._counts[stem]}"

    def part_soup(self, role, pivot, kind, axis, limit, parent):
        solids = bp.Solids()
        self.moving[role] = {K_SOLIDS: solids, K_PIVOT: pivot, "kind": kind, "axis": axis, K_LIMIT: limit, K_PARENT: parent}
        return solids

    # ----- doors ---------------------------------------------------------------------------------------------------
    def _hinged(self, body, k, leaf, loc, stem):
        """One hinged leaf with its jamb; loc has the hinge axis at its origin."""
        du, dv = loc.du, loc.dv
        sense = du[0] * dv[1] - du[1] * dv[0]
        role = self.role(stem)
        soup = self.part_soup(role, (*loc.origin, loc.floor), "hinge", "z", sense * bp.SWING, k)
        bp.LEAVES[leaf](soup, loc, self.colours)
        bp.hinges(body, soup, loc, self.colours)

    def _door(self, body, k, run, opening, z):
        """A single or double door in an inside or outside wall."""
        axis, line, thick = run
        kind, leaf = opening[:2]
        u, way, sign = opening[2], opening[3], opening[-1]
        along, across = ALONG[axis]
        dv = (across[0] * way, across[1] * way)
        clear = self._clear(kind)
        ends = [opening[4]] if kind == "door" else [-1, 1]
        stem = self._door_name(k, run, u, way)
        for end in ends:
            origin = at(axis, line, u + end * clear / 2, way * (thick / 2 + bp.KNUCKLE))
            loc = bp.Local(origin, (-end * along[0], -end * along[1]), dv, z)
            self._hinged(body, k, leaf, loc, stem + ("" if kind == "door" else "_L" if end < 0 else "_R"))
            if end == ends[0]:
                bp.door_frame(body, loc, clear, thick, self.colours)
        if sign:
            self._sign(body, run, u, sign, z)

    def _door_name(self, k, run, u, way):
        """Door<room>, from the room it belongs to (the side that is not the corridor), or ExitWest / ExitEast / DoorRoof."""
        axis, line, thick = run
        if k == self.n:
            return "DoorRoof"
        if axis == "y" and (line <= 0 or line >= self.width):
            return "ExitWest" if line <= 0 else "ExitEast"
        sides = [self.room_at(k, *at(axis, line, u, v * (thick / 2 + 0.2))) for v in (way, -way)]
        rooms = sorted((r for r in sides if r), key=lambda r: r[1] == "corridor")
        return f"Door{rooms[0][0]}" if rooms else "Door"

    def _sign(self, body, run, u, side, z):
        """A lit box over a door, on the given side of its wall."""
        axis, line, thick = run
        face = side * thick / 2
        (x0, y0), (x1, y1) = at(axis, line, u - 0.2, face), at(axis, line, u + 0.2, face + side * 0.05)
        body.box(tuple(sorted((x0, x1))), tuple(sorted((y0, y1))), (z + 2.32, z + 2.52), self.colours["sign"])

    def _panels(self, k, stem, c, x, z, parent):
        """Two sliding leaves of a lift door meeting at y=c, their thickness over x, sliding apart."""
        for end, name in ((-1, "_L"), (1, "_R")):
            y = tuple(sorted((c + end * 0.0005, c + end * LIFT_PANEL)))
            role = self.role(stem + name)
            soup = self.part_soup(role, ((x[0] + x[1]) / 2, (y[0] + y[1]) / 2, z), "slide", "y", end * LIFT_PANEL, parent)
            soup.box(x, y, (z + bp.UNDER, z + LIFT_DOOR[1] + 0.02), self.colours["car"])

    def _landing(self, body, k, run, opening, z):
        """A landing's frame, sill and doors; the shaft is on the +x side of the wall."""
        _, line, thick = run
        c = opening[1]
        half = LIFT_DOOR[0] / 2
        x = (line - thick / 2, line + thick / 2)
        for end in (-1, 1):
            body.box(x, tuple(sorted((c + end * half, c + end * (half + bp.LINING)))), (z, z + LIFT_DOOR[1] + bp.LINING), self.colours[K_FRAME])
        body.box(x, (c - half, c + half), (z + LIFT_DOOR[1], z + LIFT_DOOR[1] + bp.LINING), self.colours[K_FRAME])
        body.box((line, x[1] + 0.07), (c - half - 0.05, c + half + 0.05), (z - 0.1, z), self.colours["hardware"])
        self._panels(k, f"Lift{k + 1}", c, (x[1], x[1] + 0.04), z, k)

    def _car(self):
        """The lift car with its own doors, at the first floor."""
        lift = self.plan["lift"]
        c, front = lift["door"], lift["shaft"][0] + INNER / 2 + 0.07 + CAR_GAP
        z = self.floor_z(0)
        travel = (self.n - 1) * STOREY
        body = self.levels[0]
        parent = 0
        if travel:
            body = self.part_soup("LiftCar", (front, c, z), "lift", "z", travel, 0)
            parent = "LiftCar"
        steel = self.colours["car"]
        back = front + 1.825
        body.box((front, back), (c - 0.99, c + 0.99), (z - 0.13, z), self.colours["hardware"])
        for end in (-1, 1):
            body.box((front + 0.04, front + 0.085), tuple(sorted((c + end * 0.45, c + end * 0.95))), (z, z + 2.3), steel)
            body.box((front + 0.04, back), tuple(sorted((c + end * 0.95, c + end * 0.99))), (z, z + 2.3), steel)
        body.box((front + 0.04, front + 0.085), (c - 0.45, c + 0.45), (z + LIFT_DOOR[1], z + 2.3), steel)
        body.box((back - 0.04, back), (c - 0.95, c + 0.95), (z, z + 2.3), steel)
        body.cell((front, back), (c - 0.99, c + 0.99), (z + 2.3, z + 2.36), steel, steel, [((front + back) / 2, c)], self.colours)
        body.box((back - 0.11, back - 0.07), (c - 0.75, c + 0.75), (z + 0.9, z + 0.94), self.colours[K_FRAME])
        for end in (-0.7, 0.7):
            body.box((back - 0.07, back - 0.04), (c + end - 0.02, c + end + 0.02), (z + 0.9, z + 0.94), self.colours[K_FRAME])
        self._panels(0, "LiftCarDoor", c, (front + 0.005, front + 0.04), z, parent)

    # ----- windows and the entrance --------------------------------------------------------------------------------
    def _window(self, body, side, opening, z, sill_stone=True):
        """An outside window; z is the floor its sill height is measured from."""
        axis, line, _, out = self.outer_run(side)
        u, w, sill, h = opening[1:5]
        spec = self.style[K_WINDOW]
        origin = at(axis, line, u - w / 2, (out[0] + out[1]) * OUTER / 2)
        loc = bp.Local(origin, ALONG[axis][0], out, z + sill)
        bp.WINDOWS[spec["type"]](body, loc, (w, h), spec[K_DEPTH], self.colours, spec)
        if sill_stone:
            bp.window_sill(body, loc, w, spec[K_DEPTH] + 0.02, self.colours)

    def _glazed(self, body, run, opening, z):
        """A closed window in an inside wall, its frame on the side `way`."""
        axis, line, thick = run
        u, w, sill, h, way = opening[1:6]
        along, across = ALONG[axis]
        loc = bp.Local(at(axis, line, u - w / 2, way * thick / 2), along, (across[0] * way, across[1] * way), z + sill)
        spec = self.style[K_WINDOW]
        bp.WINDOWS[spec["type"]](body, loc, (w, h), (thick - spec[K_FRAME]) / 2, self.colours, spec)

    def _entrance(self, k, side, opening):
        axis, line, _, out = self.outer_run(side)
        spec = dict(self.style[K_ENTRANCE], wall=OUTER, ceiling=CEILING)
        loc = bp.Local(at(axis, line, opening[1], (out[0] + out[1]) * OUTER / 2), ALONG[axis][0], out, self.floor_z(k))
        leaves = [bp.Solids(), bp.Solids()]
        upper = self.levels[k + 1] if self.n > 1 else None
        pivots = bp.ENTRANCES[spec["type"]](self.levels[k], upper, leaves, loc, spec, self.colours)
        for soup, pivot, name in zip(leaves, pivots, ("MainDoor_L", "MainDoor_R")):
            sense = pivot.du[0] * pivot.dv[1] - pivot.du[1] * pivot.dv[0]
            self.moving[name] = {K_SOLIDS: soup, K_PIVOT: (*pivot.origin, pivot.floor), "kind": "hinge", "axis": "z", K_LIMIT: sense * bp.SWING, K_PARENT: k}

    def _opening(self, k, run, opening, side=None):
        """What fills one opening of a storey's wall."""
        body, z = self.levels[k], self.floor_z(k)
        kind = opening[0]
        if kind in (K_WINDOW, "bay"):
            self._window(body, side, opening, z)
        elif kind == "glazed":
            self._glazed(body, run, opening, z)
        elif kind == K_ENTRANCE:
            self._entrance(k, side, opening)
        elif kind == "lift":
            self._landing(body, k, run, opening, z)
        else:
            self._door(body, k, run, opening, z)

    # ----- a storey ------------------------------------------------------------------------------------------------
    def storey(self, k):
        floor, body, z = self.plan_of(k), self.levels[k], self.floor_z(k)
        height = (z, z + CEILING)
        for side in SIDES:
            axis, line, span, _ = self.outer_run(side)
            openings = floor[K_OUTER].get(side, [])
            run = (axis, line, OUTER)
            self._wall(body, k, run, span, height, [self._hole(o, z) for o in openings])
            for o in openings:
                self._opening(k, run, o, side)
        for axis, line, u0, u1, openings in floor["walls"]:
            run = (axis, line, INNER)
            self._wall(body, k, run, self._ends(floor, axis, line, u0, u1), height, [self._hole(o, z) for o in openings])
            for o in openings:
                self._opening(k, run, o)
        for stair in self.plan[K_STAIRS]:
            self._stair(k, stair)
        if k == 0:
            self._piers(0, 0, (0.0, z + CEILING))
        self._slots(k)

    def _stair(self, k, stair):
        """The flights that start on storey k and the guard on its floor's open edge."""
        x0, x1 = self.hall(stair)
        y0, z = stair["y"][1], self.floor_z(k)
        up = self.flight_up(stair, k)
        if up:
            bp.stair(self.levels[k], x0, x1, y0, z, self.depth - OUTER / 2, FLIGHT, self.colours)
        if k:
            guard_from = x0 + FLIGHT if up else x0
            if k == self.n:
                guard_from = stair["x0"] + OUTER / 2
            bp.guard(self.levels[k], guard_from, x1 - FLIGHT, y0, z, self.colours)

    # ----- the floor between two storeys ----------------------------------------------------------------------------
    def _lights(self, k):
        """Where the ceiling lights of storey k are, by the room's kind."""
        out = []
        for _, kind, x0, x1, y0, y1 in self.rooms(k):
            nx, ny = self.style["lights"].get(kind, (0, 0))
            out += [(x0 + (i + 0.5) * (x1 - x0) / nx, y0 + (j + 0.5) * (y1 - y0) / ny) for i in range(nx) for j in range(ny)]
        return out

    def _clip(self, x0, x1, y0, y1):
        """A room's rectangle up to the outside walls' inner faces."""
        half = OUTER / 2
        return (max(x0, half), min(x1, self.width - half)), (max(y0, half), min(y1, self.depth - half))

    def _cell_end(self, k, kind, x0, x1, y0, y1):
        """How far back the floor of a room on level k reaches: None when there is none, short of the flights in a stair hall."""
        if kind == "lift" and k < self.n:
            return None
        if kind == K_STAIR and k:
            stair = next(s for s in self.plan[K_STAIRS] if x0 <= (s["x0"] + s["x1"]) / 2 <= x1)
            if self.flight_up(stair, k - 1):
                return stair["y"][1]
        return y1

    def floors(self, k):
        """The floor of level k with the ceiling of the storey below on its underside."""
        z = self.floor_z(k)
        bottom = 0.0 if k == 0 else z - (STOREY - CEILING)
        lights = self._lights(k - 1) if k else []
        for _, kind, x0, x1, y0, y1 in self.rooms(k):
            end = self._cell_end(k, kind, x0, x1, y0, y1)
            if end is None:
                continue
            x, y = self._clip(x0, x1, y0, end)
            top = self.style["floor"][kind] if k < self.n else self.colours["roof"]
            side = self.colours["ceiling"]
            here = [(a, b) for a, b in lights if x[0] < a < x[1] and y[0] < b < y[1]]
            self.levels[k].cell(x, y, (bottom, z), top, side, here, self.colours)

    def band(self, k):
        """What is between the ceiling of storey k-1 and floor k: the outside wall, the stair windows, the band course and the walls of the shafts."""
        z = self.floor_z(k)
        below, body = z - STOREY, self.levels[k]
        height = (z - (STOREY - CEILING), z)
        spec = self.style["stair_window"]
        windows = []
        for stair in self.plan[K_STAIRS]:
            if self.flight_up(stair, k - 1):
                windows.append((K_WINDOW, sum(self.hall(stair)) / 2, spec[K_WIDTH], CEILING + 0.06, spec[K_HEIGHT]))
        for side in SIDES:
            axis, line, span, _ = self.outer_run(side)
            holes = windows if side == "back" else []
            self._wall(body, min(k, self.n - 1), (axis, line, OUTER), span, height, [self._hole(o, below) for o in holes], dado=False)
            for o in holes:
                self._window(body, side, o, below, sill_stone=False)
        self._course(body, z)
        self._liners(k, height)
        if k < self.n:
            self._piers(k, k, (height[0], z + CEILING))

    def _course(self, body, z):
        spec = self.style["course"]
        half, out = OUTER / 2, spec[K_DEPTH]
        rows = (z - spec[K_HEIGHT] + 0.04, z + 0.04)
        w, d = self.width, self.depth
        trim = self.colours["trim"]
        body.box((-half - out, w + half + out), (-half - out, -half + 0.02), rows, trim)
        body.box((-half - out, w + half + out), (d + half - 0.02, d + half + out), rows, trim)
        body.box((-half - out, -half + 0.02), (-half + 0.02, d + half - 0.02), rows, trim)
        body.box((w + half - 0.02, w + half + out), (-half + 0.02, d + half - 0.02), rows, trim)

    def _liners(self, k, height):
        """Where no floor closes the slab's depth (stair flights, the lift shaft) the walls run on up through it, up to the walls' centre lines."""
        body = self.levels[k]
        half = INNER / 2
        for stair in self.plan[K_STAIRS]:
            if not self.flight_up(stair, k - 1):
                continue
            x = (stair["x0"], stair["x0"] + half) if stair["x0"] > 0 else (stair["x1"] - half, stair["x1"])
            body.box(x, (stair["y"][1], self.depth - OUTER / 2), height, self.style[K_INSIDE][K_STAIR])
        lift = self.plan["lift"]
        if not lift or k >= self.n:
            return
        x0, x1, y0, y1 = lift["shaft"]
        colour = self.style[K_INSIDE]["lift"]
        body.box((x0, x0 + half), (y0, y1), (height[0], height[1] - 0.1), colour)                     # under the landing's sill
        body.box((x1 - half, x1), (y0, y1), height, colour)
        body.box((x0 + half, x1 - half), (y0, y0 + half), height, colour)
        body.box((x0 + half, x1 - half), (y1 - half, y1), height, colour)

    # ----- piers ----------------------------------------------------------------------------------------------------
    def pier_places(self, k, side):
        """The middles of the piers on a side: between bays that are close together and at both ends of each run of them."""
        bays = sorted((o[1], o[2]) for o in self.plan_of(k)[K_OUTER].get(side, []) if o[0] == "bay")
        runs = []
        for u, w in bays:
            if runs and u - w / 2 - (runs[-1][-1][0] + runs[-1][-1][1] / 2) < 1.2:
                runs[-1].append((u, w))
            else:
                runs.append([(u, w)])
        out = []
        for run in runs:
            if len(run) < 2:
                continue
            gap = run[1][0] - run[1][1] / 2 - run[0][0] - run[0][1] / 2
            out.append(run[0][0] - run[0][1] / 2 - gap / 2)
            out += [u + w / 2 + gap / 2 for u, w in run]
        return out

    def _piers(self, level, k, z):
        """The piers of storey k's bays over the heights z, in the node of `level`."""
        spec = self.style.get("piers")
        if not spec:
            return
        for side in SIDES:
            axis, line, _, out = self.outer_run(side)
            face = (out[0] + out[1]) * OUTER / 2
            loc = bp.Local(at(axis, line, 0.0, face), ALONG[axis][0], out)
            for u in self.pier_places(k, side):
                loc.box(self.levels[level], (u - spec[K_WIDTH] / 2, u + spec[K_WIDTH] / 2), (0.0, spec[K_DEPTH]), z, self.colours["wall"])

    # ----- the roof -------------------------------------------------------------------------------------------------
    def _house(self, stair, gaps):
        """The stair house on the roof: walls, a door out onto the deck and its own roof."""
        deck = self.floor_z(self.n)
        body = self.levels[self.n]
        half = OUTER / 2
        x0, x1 = stair["x0"], stair["x1"]
        y0, d = stair["y"][0], self.depth
        leaf, u, hinge = self.plan["roof"]["door"]
        door = ("door", leaf, u, -1, hinge, 0)
        inside = self.style[K_INSIDE][K_STAIR]

        def paint(normal, centre):
            x, y = centre[0] + normal[0] * 0.05, centre[1] + normal[1] * 0.05
            return inside if x0 + half - 0.01 < x < x1 - half + 0.01 and y0 + half - 0.01 < y < d - half + 0.01 else self.colours["wall"]

        rows = (deck, deck + CEILING)
        a, b, lo, hi = self._hole(door, deck)
        for x in ((x0 - half, a), (b, x1 + half)):
            body.box(x, (y0 - half, y0 + half), rows, paint, cuts=((), (y0,), ()))
        body.box((a, b), (y0 - half, y0 + half), (hi, rows[1]), paint, cuts=((), (y0,), ()))
        body.box((x0 - half, x1 + half), (d - half, d + half), rows, paint)
        for x in ((x0 - half, x0 + half), (x1 - half, x1 + half)):
            body.box(x, (y0 + half, d - half), rows, paint)
        self._door(body, self.n, ("x", y0, OUTER), door, lo)
        self._house_roof(body, (x0 - half, x1 + half), (y0 - half, d + half), rows[1])
        gaps.setdefault("back", []).append((x0 - half, x1 + half))
        if x1 >= self.width:
            gaps.setdefault("east", []).append((y0 - half, d + half))
        if x0 <= 0:
            gaps.setdefault("west", []).append((y0 - half, d + half))

    def _house_roof(self, body, x, y, z):
        out = self.style["roof"]["cap_out"]
        body.box(x, y, (z, z + 0.22), self.colours["wall"])
        body.box((x[0] - out, x[1] + out), (y[0] - out, y[1] + out), (z + 0.22, z + 0.34), self.colours["trim"])
        body.box((x[0] + 0.2, x[1] - 0.2), (y[0] + 0.2, y[1] - 0.2), (z + 0.34, z + 0.38), self.colours["roof"])

    def roof(self):
        n = self.n
        body, deck = self.levels[n], self.floor_z(n)
        self.floors(n)
        self.band(n)
        gaps = {}
        for stair in self.plan[K_STAIRS]:
            if stair["roof"]:
                self._house(stair, gaps)
                self._stair(n, stair)
        spec = dict(self.style["roof"], wall=OUTER)
        bp.ROOFS[spec["type"]](body, self.plan["size"], deck, spec, self.colours, gaps)
        self._piers(n, n - 1, (deck - (STOREY - CEILING), deck + spec[K_HEIGHT]))
        for x, y in self.plan["roof"]["units"]:
            bp.roof_unit(body, x, y, deck, self.colours)
        for x in self.plan["roof"]["scuppers"]:
            body.box((x - 0.15, x + 0.15), (self.depth - 0.22, self.depth + 0.23), (deck + 0.003, deck + 0.13), self.colours[K_FRAME])
        x, y = self.plan["roof"]["slot"]
        self._slot("Roof", (x, y, deck), (2.0, 2.0, 2.0))

    # ----- the ground -----------------------------------------------------------------------------------------------
    def foundation(self):
        """Under and round the first floor: the footing, the plinth, and the way up to every outside door."""
        half = OUTER / 2 + STEP_OUT
        w, d, top = self.width, self.depth, self.plan[K_GROUND]
        stone, inner = self.colours[K_PLINTH], OUTER / 2
        self.root.box((-half, w + half), (-half, d + half), (-FOUNDATION, 0.0), stone)
        self.root.box((-half, w + half), (-half, inner), (0.0, top), stone)
        self.root.box((-half, w + half), (d - inner, d + half), (0.0, top), stone)
        self.root.box((-half, inner), (inner, d - inner), (0.0, top), stone)
        self.root.box((w - inner, w + half), (inner, d - inner), (0.0, top), stone)
        for side in SIDES:
            for o in self.plan_of(0)[K_OUTER].get(side, []):
                if o[0] == K_ENTRANCE:
                    self._ramp(side, o[1])
                elif o[0] in ("door", K_DOUBLE):
                    self._step(side, o[2])

    def _outside(self, side, u):
        """Local axes at the plinth's face below a door, b pointing away from the building."""
        axis, line, _, out = self.outer_run(side)
        return bp.Local(at(axis, line, u, (out[0] + out[1]) * (OUTER / 2 + STEP_OUT)), ALONG[axis][0], out)

    def _ramp(self, side, u):
        """A landing 1.8 m deep level with the floor and a ramp of 1 in 12 in front of it, as wide as the lobby."""
        spec, top = self.style[K_ENTRANCE], self.plan[K_GROUND]
        loc = self._outside(side, u)
        half = spec["landing"] / 2
        deep = 1.8 - STEP_OUT
        loc.box(self.root, (-half, half), (0.0, deep), (0.0, top), self.colours[K_PLINTH])
        _, y = loc.point(0.0, deep)                              # the entrance is in the front
        x, _ = loc.point(0.0, 0.0)
        self.root.extrude_x([(y - 12 * top, 0.0), (y, 0.0), (y, top)], x - half, x + half, self.colours[K_PLINTH])

    def _step(self, side, u):
        """A landing outside a side door and one step down from it."""
        top = self.plan[K_GROUND]
        loc = self._outside(side, u)
        loc.box(self.root, (-1.3, 1.3), (0.0, 1.4), (0.0, top), self.colours[K_PLINTH])
        loc.box(self.root, (-1.3, 1.3), (1.4, 1.75), (0.0, top / 2), self.colours[K_PLINTH])

    # ----- slots ----------------------------------------------------------------------------------------------------
    def _slot(self, name, position, size):
        x, y, z = position
        self.slot(name if name.startswith("Room_") else f"Room_{name}", (x - self.width / 2, y - self.depth / 2, z), size)

    def _slots(self, k):
        z = self.floor_z(k)
        for name, kind, x0, x1, y0, y1 in self.rooms(k):
            x, y = self._clip(x0, x1, y0, y1)
            if kind == K_STAIR:
                stair = next(s for s in self.plan[K_STAIRS] if x0 <= (s["x0"] + s["x1"]) / 2 <= x1)
                self._slot(name, ((x0 + x1) / 2, stair["y"][1] - 0.6, z), (x1 - x0 - INNER, 1.2, CEILING))
            elif kind != "lift" or k == 0:
                self._slot(name, (sum(x) / 2, sum(y) / 2, z), (x[1] - x[0] - INNER, y[1] - y[0] - INNER, CEILING))

    # ----- building it ------------------------------------------------------------------------------------------------
    def build(self):
        self.foundation()
        for k in range(self.n):
            self.floors(k)
            if k:
                self.band(k)
            self.storey(k)
        if self.plan["lift"]:
            self._car()
        self.roof()

    def _object(self, name, solids, origin, coll):
        """A flat-shaded mesh object from plan-space solids, its origin at the plan point `origin`, painted from the palette."""
        shift = Vector((self.width / 2, self.depth / 2, 0.0))
        full = common.name_prefix() + name
        me = bpy.data.meshes.new(full)
        me.from_pydata([Vector(v) - Vector(origin) for v in solids.verts], [], solids.faces)
        me.update()
        obj = bpy.data.objects.new(full, me)
        coll.objects.link(obj)
        me.materials.append(common.palette_material())
        uv = me.uv_layers.new(name="UVMap").data
        for poly, colour in zip(me.polygons, solids.colours):
            poly.use_smooth = False
            index = common.swatch_index(colour)
            spot = ((index % common.GRID + 0.5) / common.GRID, 1.0 - (index // common.GRID + 0.5) / common.GRID)
            for loop in poly.loop_indices:
                uv[loop].uv = spot
        return obj, Vector(origin) - shift

    def finish(self, collection_name=None):
        self.build()
        coll = common.fresh_collection(collection_name or self.name)
        common.setup_scene()
        pre = common.name_prefix()
        names = [f"Storey{k + 1}" for k in range(self.n)] + ["Roof"]
        self.groups = dict.fromkeys([*names, *self.moving])
        self._retire_stale_roles(pre)
        root, _ = self._object(self.name, self.root, (self.width / 2, self.depth / 2, 0.0), coll)
        nodes = {}                                    # parent key -> (object, where its origin is in the model)
        for k, (name, solids) in enumerate(zip(names, self.levels)):
            obj, where = self._object(name, solids, (self.width / 2, self.depth / 2, self.floor_z(k)), coll)
            obj.parent, obj.location = root, where
            obj["storey"], obj["storey_name"] = k, "Roof" if k == self.n else f"Floor {k + 1}"
            nodes[k] = (obj, where)
        parts = {}
        for role, m in sorted(self.moving.items(), key=lambda item: isinstance(item[1][K_PARENT], str)):
            obj, where = self._object(role, m[K_SOLIDS], m[K_PIVOT], coll)
            parent, origin = nodes[m[K_PARENT]]
            obj.parent, obj.location = parent, where - origin
            nodes[role] = (obj, where)
            parts[role] = {"kind": m["kind"], "axis": m["axis"], K_PIVOT: [round(v, 4) for v in where], K_LIMIT: round(m[K_LIMIT], 4), "rest": 0.0}
        reg = {"parts": parts, "slots": {}}
        self._place_slots(root, coll, pre, reg)
        props_lib.INTERACTIONS[self.name] = reg
        self.groups = {}
        return root, coll
