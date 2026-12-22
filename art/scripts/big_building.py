"""A walk-through building made from two inputs: a PLAN (storeys, rooms, walls, openings, stairs, lifts) and a STYLE (colours by role, window unit,
entrance, skin, piers, band courses, roof). A building's own script holds one of each (school_wing.py, hospital.py, university_hall.py). Stairs are
in big_stairs.py, lifts in big_lifts.py, footprints in big_outline.py, the solids in big_parts.py and big_facade.py, a raked theatre in
big_theatre.py and the classical pieces (porch, columns, pediment, hipped roof, open floors) in big_portico.py.

The plan's x and y are wall centre lines; the model is shifted so that the middle of `size` is the origin. The GLB has a node for each storey and
one for the roof under the root (foundation, plinth, steps): everything cuts at the ceiling plane, so hiding a storey and all above it opens the
rooms below. Doors, landing doors and lift cars are moving parts, children of their storey; rooms are slots.

The plan:
  size      (width, depth): the bounding box of the outside walls' centre lines; the first storey fills it unless it has a footprint of its own
  ground    the first floor's height
  risers    risers in one flight (two flights to a storey), 12 unless said
  ceiling, outer_wall, inner_wall   floor to ceiling and the walls' thicknesses (2.9, 0.30, 0.15 unless said)
  step      (riser, tread) of the stairs, (0.165, 0.28) unless said
  inside_doors  {leaf: (width, height)} of the leaves that are not the usual 0.915 x 2.13
  share     True: storeys and door leaves that are alike share their mesh data (each storey's walls and stairs go into child nodes of the storey's)
  storeys   the floor plans from the bottom up, as keys of `floors`; a storey can be repeated or left out
  floors    key -> {"footprint": [(x0, x1, y0, y1)], "rooms": [(name, kind, x0, x1, y0, y1)],
                    "walls": [(axis, line, u0, u1, openings[, thickness])], "outer": {side: openings}}
            A room's name that ends in "+" is the rest of an L-shaped room (floor and walls, no slot of its own).
            The footprint is the union of its rectangles (L shapes, courtyards, set-backs); where a storey has nothing above it, it gets a roof with a
            parapet there. A side is "front", "back", "west" or "east" on the bounding box, else (axis, line). ("{n}" in a room's name is the
            storey's number, from 1.)
  stairs    see big_stairs.py, any number, climbing any of four ways
  lifts     see big_lifts.py
  marks     {(axis, line): [(u, z, side)]}: hospital signs (a white H on a blue square) in the colour of an outside wall
  panels    {(axis, line): [(u0, u1, z0, z1)]}: fields of an outside wall in the frames' colour, which make one glass front of windows over windows
  roof      {"units": [(x, y)], "scuppers": [x], "door": (leaf, u, hinge), "slot": (x, y), "plant": (x0, x1, y0, y1, height, mark),
             "pad": (x, y, radius)}
  decks     {level: {"units": [(x, y)]}}: what stands on the roof of a lower wing
  theatre   see big_theatre.py; porch, portico, guards, liners, hatch: see big_portico.py
  open      kinds of room that have no floor of their own (a room taller than a storey, the theatre)
An opening is one of
  ("window" or "bay", u, width, sill, height)        ("glazed", u, width, sill, height, way)     ("open", u, width, height)
  ("door", leaf, u, way, hinge, sign)                ("double", leaf, u, way, sign)              ("uneven", leaf, u, way, hinge, sign)
  ("sliding", u, width, way, name)                   ("entrance", u)                             ("lift", u, tag)
  ("sunk", leaf, u, way, hinge, sign): a door down at the theatre's front floor, out into a sunk landing
u runs along the wall; way is +1 when a door opens (or slides over the face) towards +y (a wall along x) or +x (a wall along y); hinge is -1 at the
low end of u; sign is the side (+1, -1 or 0) that carries an exit sign. A bay is a window with piers beside it.
"""

import math

import bpy
from mathutils import Vector

import common
import props_lib
import big_parts as bp
import big_facade as bf
import big_outline as bo
from big_lifts import Lifts
from big_portico import Portico
from big_stairs import Stairs
from big_theatre import Theatre
from props_lib import Prop

# names used over and over in the plan and the style
K_DEPTH = "depth"
K_DOOR = "door"
K_DOUBLE = "double"
K_ENTRANCE = "entrance"
K_FOOTPRINT = "footprint"
K_FRAME = "frame"
K_GROUND = "ground"
K_HEIGHT = "height"
K_INSIDE = "inside"
K_LIMIT = "limit"
K_OUTER = "outer"
K_PARENT = "parent"
K_PIERS = "piers"
K_HARDWARE = "hardware"
K_SCUPPERS = "scuppers"
K_SHARE = "share"
K_OPENING = "opening"
K_FRONT = "front"
K_PIVOT = "pivot"
K_PLINTH = "plinth"
K_SKIN = "skin"
K_SOLIDS = "solids"
K_SLIDING = "sliding"
K_STAIR = "stair"
K_STAIRS = "stairs"
K_UNEVEN = "uneven"
K_SUNK = "sunk"
K_WIDTH = "width"
K_WINDOW = "window"

OUTER = 0.30                 # the outside walls
INNER = 0.15
CEILING = 2.9                # floor to ceiling
FOUNDATION = 0.3             # how far the foundation reaches under the ground
STEP_OUT = 0.04              # the plinth stands this far proud of the wall
WIDE_LEAVES = (1.1, 0.3)     # the two leaves of an uneven doorway
HINGED = (K_DOOR, K_DOUBLE, K_UNEVEN, K_SUNK)
ALONG = {"x": ((1, 0), (0, 1)), "y": ((0, 1), (1, 0))}        # a wall's axis -> (the unit along it, the unit across it)


def at(axis, line, u, v=0.0):
    """The plan point u along a wall on `line`, v across it."""
    return (u, line + v) if axis == "x" else (line + v, u)


def u_of(opening):
    """Where along its wall an opening is."""
    return opening[2] if opening[0] in HINGED else opening[1]


def outward(seg):
    return (0, seg.out) if seg.axis == "x" else (seg.out, 0)


class Building(Stairs, Lifts, Theatre, Portico, Prop):
    def __init__(self, name, plan, style):
        super().__init__(name)
        self.plan, self.style = plan, style
        self.colours = style["colours"]
        self.width, self.depth = plan["size"]
        self.n = len(plan["storeys"])
        self.risers = plan.get("risers", bp.RISERS)
        self.step_size = plan.get("step", bp.STEP_SIZE)
        self.rise = 2 * self.risers * self.step_size[0]
        self.outer_thickness = plan.get("outer_wall", OUTER)
        self.inner_thickness = plan.get("inner_wall", INNER)
        self.ceiling = plan.get("ceiling", CEILING)
        self.root = bp.Solids()
        self.levels = [bp.Solids() for _ in range(self.n + 1)]               # the storeys and, last, the roof
        self.fit = [bp.Solids() for _ in range(self.n + 1)] if plan.get(K_SHARE) else self.levels          # their walls
        self.steps = [bp.Solids() for _ in range(self.n + 1)] if plan.get(K_SHARE) else self.levels        # and their stairs
        self.moving = {}             # role -> {"solids", "pivot", "kind", "axis", "limit", "parent"}
        self._names = set()

    # ----- the plan ------------------------------------------------------------------------------------------------
    def floor_z(self, k):
        return self.plan[K_GROUND] + k * self.rise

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

    def footprint(self, k):
        """The rectangles of storey k; nothing over the top storey."""
        if k >= self.n:
            return []
        return self.plan_of(k).get(K_FOOTPRINT, [(0.0, self.width, 0.0, self.depth)])

    def outline(self, k):
        return bo.boundary(self.footprint(k))

    def on_outline(self, x, y, outline=None):
        """Whether a plan point lies on an outside wall's line, of any storey unless an outline is given."""
        segs = outline if outline is not None else [s for k in range(self.n) for s in self.outline(k)]
        for s in segs:
            along, across = (x, y) if s.axis == "x" else (y, x)
            if abs(across - s.line) < 1e-6 and s.a - 1e-6 <= along <= s.b + 1e-6:
                return True
        return False

    def side(self, seg):
        """The name of a stretch of outline on the bounding box, else (axis, line): what the plan's "outer" is keyed by."""
        low, high = (K_FRONT, "back") if seg.axis == "x" else ("west", "east")
        limit = self.depth if seg.axis == "x" else self.width
        if seg.out < 0 and abs(seg.line) < 1e-6:
            return low
        if seg.out > 0 and abs(seg.line - limit) < 1e-6:
            return high
        return seg.axis, seg.line

    def openings(self, k, seg):
        return [o for o in self.plan_of(k)[K_OUTER].get(self.side(seg), []) if seg.a - 1e-6 <= u_of(o) <= seg.b + 1e-6]

    # ----- painting ------------------------------------------------------------------------------------------------
    def _wall_paint(self, k, base, dado, top=None, skin=None, reveal=None):
        """The colour of a wall's face: the room it looks into, or the outside. base is the floor the dado is measured from; skin = (Skin, seg)."""
        style = self.style

        def paint(normal, centre):
            if normal[2] > 0.5:                            # what a storey taken off shows of a wall
                return top or self.colours["wall"]
            if reveal and abs(normal[reveal[0]]) < 0.5 and (centre[reveal[0]] - reveal[1]) * reveal[2] > 0:    # outside the frames
                return self.colours["wall"]
            room = self._faced(k, normal, self._room_side(reveal, normal, centre))
            if room is None:                               # an inside wall has no outside: its reveals are the inside colour
                return top or self._outside_colour(skin, normal, centre)
            kind = room[1]
            if dado and kind in style["dado"] and centre[2] < base + style["dado_height"]:
                return style["dado"][kind]
            return style[K_INSIDE][kind]
        return paint

    @staticmethod
    def _room_side(reveal, normal, centre):
        """A point of a reveal moved to the room's side of the wall's line, so that the whole of it looks into the room and its dado runs level."""
        if not reveal or abs(normal[reveal[0]]) >= 0.5:
            return centre
        moved = list(centre)
        moved[reveal[0]] = reveal[3]
        return moved

    def _outside_colour(self, skin, normal, centre):
        if skin:
            look, seg = skin
            across = 1 if seg.axis == "x" else 0
            if normal[across] * seg.out > 0.5:
                return look.colour(centre[1 - across], centre[2])
        return self.colours["wall"]

    def _faced(self, k, normal, centre):
        """The room a face looks into, or None. A face whose middle is in line with a partition looks to either side of it."""
        x, y = centre[0] + normal[0] * 0.05, centre[1] + normal[1] * 0.05
        half, area = self.outer_thickness / 2, self.footprint(min(k, self.n - 1))
        inside = all(bo.inside(area, x + dx, y + dy) for dx, dy in ((-half, 0), (half, 0), (0, -half), (0, half)))     # not in an outside wall
        for step in (0.0, 0.12, -0.12) if inside else (0.0,):
            room = self.room_at(k, x - normal[1] * step, y + normal[0] * step)
            if room:
                return room
        return None

    def skin(self, seg, z=None, level=None):
        """What the outside of a stretch of wall shows: of a storey (z = its floor) or of the band between two (level = its joint's height)."""
        spec = self.style.get(K_SKIN)
        key = (seg.axis, seg.line)
        marks = self.plan.get("marks", {}).get(key, [])
        dark = list(self.plan.get("panels", {}).get(key, []))
        if not spec and not marks and not dark:
            return None
        spec = spec or {}
        rows = self._courses(spec.get("courses"))
        if spec.get("ribbon") and z is not None and seg.axis == "x":
            dark += self._ribbon(seg, z, spec["ribbon"])
        return bf.Skin(self.colours, spec.get("step"), dark, level if spec.get("level") else None, marks, rows)

    def _courses(self, spec):
        """The heights of the level joints of a rusticated base: spec = (up to what height, how far apart)."""
        if not spec:
            return ()
        base = self.plan[K_GROUND]
        return tuple(base + spec[1] * i for i in range(1, int((spec[0] - base) / spec[1]) + 1))

    def _ribbon(self, seg, z, pier):
        """The dark fields between a storey's windows that stand no further apart than `pier`, which joins them into one band."""
        windows = sorted((o for o in self.openings(self._level_of(z), seg) if o[0] == K_WINDOW), key=lambda o: o[1])
        out = []
        for one, other in zip(windows, windows[1:]):
            start, end = one[1] + one[2] / 2, other[1] - other[2] / 2
            if end - start <= pier:
                low = z + max(one[3], other[3])
                out.append((start - 0.02, end + 0.02, low, z + min(one[3] + one[4], other[3] + other[4])))
        return out

    def _level_of(self, z):
        return round((z - self.plan[K_GROUND]) / self.rise)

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

    def _reveal(self, run, out):
        """How an outside wall's reveals are painted: ((the plan axis across it, the plane of the windows' frames, outwards, a place on the room's
        side of the wall's line), where to cut the reveals at the frames, with the room's face, or None where they reach the inner face)."""
        axis, line, thick = run
        window = self.style[K_WINDOW]
        frame = line + out * (thick / 2 - window[K_DEPTH])
        inner = thick - window[K_DEPTH] - window[K_FRAME]                        # what is left of the wall behind a frame
        cut = None
        if inner > 0.01:
            cut = (frame, 0 if out > 0 else 1)
        return (1 if axis == "x" else 0, frame - out * 0.001, out, line - out * 0.07), cut

    def _wall(self, soup, k, run, span, z, holes, dado=True, skin=None, under=None, out=0):
        """A wall on run = (axis, line, thickness) over span along it and z, left open at holes [(u0, u1, z0, z1)]. under: the colour of its
        underside where it is seen from the room below."""
        thick = run[2]
        cuts_u = self._colour_changes(k, run, span, dado)
        reveal, split = self._reveal(run, out) if out else (None, None)
        paint = self._wall_paint(k, z[0], dado, self.style["wall_top"] if thick < self.outer_thickness else None, skin, reveal)
        paint = self._with_underside(paint, under)
        for u0, u1, z0, z1 in self._pieces(span, z, holes):
            if u1 - u0 < 1e-4 or z1 - z0 < 1e-4:
                continue
            cuts_z = [z[0] + self.style["dado_height"]] if dado and self._banded(k, run, (u0, u1), cuts_u) else []
            self._wall_piece(soup, run, ((u0, u1), (z0, z1)), paint, (cuts_u, cuts_z), skin,
                             split if any(u0 <= h[1] + 1e-4 and u1 >= h[0] - 1e-4 for h in holes) else None)

    def _wall_piece(self, soup, run, piece, paint, inner, skin, split=None):
        """One box of a wall. inner = (cuts along, cuts in z) for the rooms' colours; with a skin, the outer face has the skin's cuts instead."""
        axis, line, thick = run
        along, z = piece
        half = thick / 2
        if skin:
            faces = [inner, inner]
            outer = skin[0].cuts(along, z)
            faces[1 if skin[1].out > 0 else 0] = outer
            soup.faced_box(axis, along, (line - half, line + half), z, paint, faces, split)
            return
        (x0, y0), (x1, y1) = at(axis, line, along[0], -half), at(axis, line, along[1], half)
        cuts_u, cuts_z = inner
        cuts = (cuts_u, (), cuts_z) if axis == "x" else ((), cuts_u, cuts_z)
        soup.box((x0, x1), (y0, y1), z, paint, cuts=cuts)

    @staticmethod
    def _with_underside(paint, under):
        if not under:
            return paint

        def shade(normal, centre):
            return under if normal[2] < -0.5 else paint(normal, centre)
        return shade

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

    def _ends(self, k, axis, line, u0, u1):
        """An inside wall stops at the face of the wall it meets: the outside walls, walls that pass through, and at corners walls along x."""
        outline = self.outline(k)
        out = []
        for end, way in ((u0, 1), (u1, -1)):
            if any(s.axis != axis and abs(s.line - end) < 1e-6 and s.a - 1e-6 <= line <= s.b + 1e-6 for s in outline):
                out.append(end + way * self.outer_thickness / 2)
                continue
            turn, thick = self._trim(self.plan_of(k), axis, line, end, self.inner_thickness)
            out.append(end + way * turn * thick / 2)
        return out

    @staticmethod
    def _trim(floor, axis, line, end, inner):
        """(+1 to stop short at this end, -1 to run on to the far face of a corner, the thickness of the wall met)."""
        for other, at_line, a, b, *rest in floor["walls"]:
            if other == axis or abs(at_line - end) > 1e-6 or not a - 1e-6 <= line <= b + 1e-6:
                continue
            thick = rest[1] if len(rest) > 1 else inner
            if a + 1e-6 < line < b - 1e-6 or axis == "y":
                return 1, thick
            return -1, thick
        return 0, inner

    def _hole(self, opening, z):
        """(u0, u1, z0, z1) of the rough opening in the wall."""
        kind = opening[0]
        if kind in (K_WINDOW, "bay", "glazed"):
            u, w, sill, h = opening[1:5]
            return u - w / 2, u + w / 2, z + sill, z + sill + h
        if kind == "open":
            u, w, h = opening[1:4]
            return u - w / 2, u + w / 2, z, z + h
        if kind == K_SUNK:
            z -= self.sunk_drop()
        if kind in (*HINGED, K_SLIDING):
            u, half = u_of(opening), self._clear(opening) / 2 + bp.LINING
            high = bp.LEAF_H if kind == K_SLIDING else self.leaf_size(opening[1])[1]
            return u - half, u + half, z, z + high + bp.HEAD_GAP + bp.LINING
        if kind == K_ENTRANCE:
            spec = self.style[K_ENTRANCE]
            return opening[1] - spec[K_OPENING] / 2, opening[1] + spec[K_OPENING] / 2, z, z + spec[K_HEIGHT]
        return self.lift_hole(opening, z)

    def leaf_size(self, leaf):
        """(width, height) of a leaf of this kind."""
        return self.plan.get("inside_doors", {}).get(leaf, (bp.LEAF_W, bp.LEAF_H))

    def _clear(self, opening):
        kind = opening[0]
        if kind == K_SLIDING:
            return opening[2]
        if kind == K_UNEVEN:
            return sum(WIDE_LEAVES) + 3 * bp.GAP
        return (2 if kind == K_DOUBLE else 1) * (self.leaf_size(opening[1])[0] + bp.GAP) + bp.GAP

    # ----- names ---------------------------------------------------------------------------------------------------
    def role(self, stem):
        """A node name nobody else has: stem, stemB, stemC, ..., a leaf's _L or _R staying last. Never stem_2: that is also what three.js calls the
        second primitive of a mesh with two materials."""
        base, end = (stem[:-2], stem[-2:]) if stem.endswith(("_L", "_R")) else (stem, "")
        name, n = stem, 1
        while name in self._names:
            n += 1
            name = f"{base}{chr(ord('A') + n - 1)}{end}"
        self._names.add(name)
        return name

    def part_soup(self, role, pivot, kind, axis, limit, parent):
        solids = bp.Solids()
        self.moving[role] = {K_SOLIDS: solids, K_PIVOT: pivot, "kind": kind, "axis": axis, K_LIMIT: limit, K_PARENT: parent}
        return solids

    # ----- doors ---------------------------------------------------------------------------------------------------
    def _hinged(self, body, k, leaf, loc, stem, pivot_z):
        """One hinged leaf with its jamb; loc has the hinge axis at its origin."""
        du, dv = loc.du, loc.dv
        sense = du[0] * dv[1] - du[1] * dv[0]
        role = self.role(stem)
        soup = self.part_soup(role, (*loc.origin, pivot_z), "hinge", "z", sense * bp.SWING, k)
        bp.LEAVES[leaf](soup, loc, self.colours)
        bp.hinges(body, soup, loc, self.colours)

    def _leaves(self, opening):
        """[(hinge end, leaf, width)] of a hinged doorway, the frame's own end first."""
        kind, leaf = opening[:2]
        if kind in (K_DOOR, K_SUNK):
            return [(opening[4], leaf, self.leaf_size(leaf)[0])]
        if kind == K_DOUBLE:
            return [(-1, leaf, self.leaf_size(leaf)[0]), (1, leaf, self.leaf_size(leaf)[0])]
        return [(opening[4], leaf, WIDE_LEAVES[0]), (-opening[4], "narrow", WIDE_LEAVES[1])]

    def _door(self, body, k, run, opening, z):
        """A single, double or uneven door in an inside or outside wall."""
        axis, line, thick = run
        u, way, sign = opening[2], opening[3], opening[-1]
        along, across = ALONG[axis]
        dv = (across[0] * way, across[1] * way)
        clear = self._clear(opening)
        stem = self._door_name(k, run, u, way)
        level = z                                                      # a hinge about z turns the same from any height on its axis
        if opening[0] == K_SUNK:
            z -= self.sunk_drop()
            stem = "ExitTheatreWest" if way < 0 else "ExitTheatreEast"
        for n, (end, leaf, width) in enumerate(self._leaves(opening)):
            origin = at(axis, line, u + end * clear / 2, way * (thick / 2 + bp.KNUCKLE))
            loc = bp.Local(origin, (-end * along[0], -end * along[1]), dv, z, width, self.leaf_size(opening[1])[1])
            suffix = ""
            if opening[0] not in (K_DOOR, K_SUNK):
                suffix = "_L" if end < 0 else "_R"
            self._hinged(body, k, leaf, loc, stem + suffix, level)
            if not n:
                bp.door_frame(body, loc, clear, thick, self.colours)
        if sign:
            self._sign(body, run, u, sign, z)
        if k == 0 and axis == "y" and (line <= 0 or line >= self.width):
            self._canopy(body, run, u, way, clear, z)

    def _canopy(self, body, run, u, way, clear, z):
        """A flat slab over an outside side door."""
        axis, line, thick = run
        spec = self.style["door_canopy"]
        loc = bp.Local(at(axis, line, u, way * thick / 2), ALONG[axis][0], (way, 0), z)
        half = clear / 2 + spec["over"]
        loc.box(body, (-half, half), (0.0, spec["reach"]), spec[K_HEIGHT], self.colours["trim"])

    def _door_name(self, k, run, u, way):
        """Door<room>, from the room it belongs to (the side that is not the corridor), or ExitWest / ExitEast / DoorRoof."""
        axis, line, thick = run
        if k == self.n:
            return "DoorRoof"
        if axis == "y" and (line <= 0 or line >= self.width):
            return "ExitWest" if line <= 0 else "ExitEast"
        sides = [self.room_at(k, *at(axis, line, u, v * (thick / 2 + 0.2))) for v in (way, -way)]
        rooms = sorted((r for r in sides if r), key=lambda r: r[1] == "corridor")
        return f"Door{rooms[0][0].rstrip('+')}" if rooms else "Door"

    def _sign(self, body, run, u, side, z):
        """A lit box over a door, on the given side of its wall."""
        axis, line, thick = run
        face = side * thick / 2
        (x0, y0), (x1, y1) = at(axis, line, u - 0.2, face), at(axis, line, u + 0.2, face + side * 0.05)
        body.box(tuple(sorted((x0, x1))), tuple(sorted((y0, y1))), (z + 2.32, z + 2.52), self.colours["sign"])

    # ----- sliding doors -------------------------------------------------------------------------------------------
    def _slide(self, k, loc, width, names):
        """Two sliding leaves over the face loc runs on, registered as parts named `names`."""
        leaves = [bp.Solids(), bp.Solids()]
        found = bf.sliding_doors(self.fit[k], leaves, loc, width, self.colours)
        axis = "x" if loc.du[0] else "y"
        for soup, ((a, b), slide), name in zip(leaves, found, names):
            x, y = loc.point(a, b)
            self.moving[self.role(name)] = {K_SOLIDS: soup, K_PIVOT: (x, y, loc.floor), "kind": "slide", "axis": axis,
                                            K_LIMIT: slide * (loc.du[0] + loc.du[1]), K_PARENT: k}

    def _sliding(self, k, run, opening, z):
        """A lined doorway with two sliding leaves on the face towards `way`."""
        axis, line, thick = run
        u, width, way, name = opening[1:5]
        along, across = ALONG[axis]
        out = (across[0] * way, across[1] * way)
        loc = bp.Local(at(axis, line, u, way * thick / 2), along, out, z)
        half = width / 2
        head = bp.LEAF_H + bp.HEAD_GAP
        for end in (-1, 1):
            loc.box(self.fit[k], tuple(sorted((end * half, end * (half + bp.LINING)))), (-thick, 0.0), (0.0, head + bp.LINING), self.colours[K_FRAME])
        loc.box(self.fit[k], (-half, half), (-thick, 0.0), (head, head + bp.LINING), self.colours[K_FRAME])
        self._slide(k, loc, width, (name + "_L", name + "_R"))

    def _canopies(self, k, seg, u, name):
        """The canopy on posts the style gives an outside doorway of the first storey."""
        spec = self.style.get("canopies", {}).get(name)
        if spec and k == 0:
            loc = bp.Local(at(seg.axis, seg.line, u, seg.out * self.outer_thickness / 2), ALONG[seg.axis][0], outward(seg), self.floor_z(0))
            bf.canopy_on_posts(self.fit[k], loc, spec[:2], spec[2], self.colours, *spec[3:])

    # ----- windows and the entrance --------------------------------------------------------------------------------
    def _window(self, body, seg, opening, z, sill_stone=True):
        """An outside window; z is the floor its sill height is measured from."""
        out = outward(seg)
        u, w, sill, h = opening[1:5]
        spec = self.style[K_WINDOW]
        origin = at(seg.axis, seg.line, u - w / 2, seg.out * self.outer_thickness / 2)
        loc = bp.Local(origin, ALONG[seg.axis][0], out, z + sill)
        bp.WINDOWS[spec["type"]](body, loc, (w, h), spec[K_DEPTH], self.colours, spec)
        if sill_stone and spec.get("sill", True):
            bp.window_sill(body, loc, w, spec[K_DEPTH] + 0.02, self.colours)
        if sill_stone and spec.get("surround"):
            self.surround(body, loc, (w, h))

    def _glazed(self, body, run, opening, z):
        """A closed window in an inside wall, its frame on the side `way`."""
        axis, line, thick = run
        u, w, sill, h, way = opening[1:6]
        along, across = ALONG[axis]
        loc = bp.Local(at(axis, line, u - w / 2, way * thick / 2), along, (across[0] * way, across[1] * way), z + sill)
        spec = self.style[K_WINDOW]
        bp.WINDOWS[spec["type"]](body, loc, (w, h), (thick - spec[K_FRAME]) / 2, self.colours, spec)

    def _entrance(self, k, seg, opening):
        spec = dict(self.style[K_ENTRANCE], wall=self.outer_thickness, ceiling=self.ceiling)
        loc = bp.Local(at(seg.axis, seg.line, opening[1], seg.out * self.outer_thickness / 2), ALONG[seg.axis][0], outward(seg), self.floor_z(k))
        if spec["type"] == "glass":
            bf.glass_front(self.fit[k], loc, spec, self.colours)
            inward = (-loc.dv[0], -loc.dv[1])
            face = bp.Local(loc.point(0.0, -self.outer_thickness), loc.du, inward, loc.floor)
            self._slide(k, face, spec["door"], ("MainDoor_L", "MainDoor_R"))
            self._canopies(k, seg, opening[1], "MainDoor")
            return
        leaves = [bp.Solids(), bp.Solids()]
        upper = self.levels[k + 1] if self.n > 1 else None
        pivots = bp.ENTRANCES[spec["type"]](self.levels[k], upper, leaves, loc, spec, self.colours)
        for soup, pivot, name in zip(leaves, pivots, ("MainDoor_L", "MainDoor_R")):
            sense = pivot.du[0] * pivot.dv[1] - pivot.du[1] * pivot.dv[0]
            self.moving[name] = {K_SOLIDS: soup, K_PIVOT: (*pivot.origin, pivot.floor), "kind": "hinge", "axis": "z", K_LIMIT: sense * bp.SWING, K_PARENT: k}

    def _opening(self, k, run, opening, seg=None):
        """What fills one opening of a storey's wall."""
        body, z = self.fit[k], self.floor_z(k)
        kind = opening[0]
        if kind in (K_WINDOW, "bay"):
            self._window(body, seg, opening, z)
        elif kind == "glazed":
            self._glazed(body, run, opening, z)
        elif kind == K_ENTRANCE:
            self._entrance(k, seg, opening)
        elif kind == "lift":
            self.landing(body, k, opening, run[2])
        elif kind == K_SLIDING:
            self._sliding(k, run, opening, z)
            if seg:
                self._canopies(k, seg, opening[1], opening[4])
        elif kind != "open":
            self._door(body, k, run, opening, z)

    # ----- a storey ------------------------------------------------------------------------------------------------
    def _outer_walls(self, k, height):
        outline = self.outline(k)
        for seg in outline:
            openings = self.openings(k, seg)
            run = (seg.axis, seg.line, self.outer_thickness)
            look = self.skin(seg, z=height[0])
            self._wall(self.fit[k], k, run, bo.span(seg, outline, self.outer_thickness / 2), height, [self._hole(o, height[0]) for o in openings],
                       skin=(look, seg) if look else None, out=seg.out)
            for o in openings:
                self._opening(k, run, o, seg)

    def _foot_trim(self, z):
        """What runs up the outside of the ground storey."""
        plinth = self.style[K_PLINTH][K_HEIGHT]
        if self.style.get(K_PIERS):
            self._piers(0, (plinth, z + self.ceiling))
        self._downpipes(0, (plinth + 0.09, z + self.ceiling))

    def storey(self, k):
        floor, body, z = self.plan_of(k), self.fit[k], self.floor_z(k)
        height = (z, z + self.ceiling)
        self._outer_walls(k, height)
        for axis, line, u0, u1, openings, *rest in floor["walls"]:
            run = (axis, line, rest[0] if rest else self.inner_thickness)
            self._wall(body, k, run, self._ends(k, axis, line, u0, u1), height, [self._hole(o, z) for o in openings])
            for o in openings:
                self._opening(k, run, o)
        for frame in self.frames():
            self.stair(k, frame)
        if k == 0:
            self._foot_trim(z)
        self._slots(k)

    # ----- the floor between two storeys ----------------------------------------------------------------------------
    def _lights(self, k):
        """Where the ceiling lights of storey k are, by the room's kind."""
        out = []
        for _, kind, x0, x1, y0, y1 in self.rooms(k):
            nx, ny = self.style["lights"].get(kind, (0, 0))
            out += [(x0 + (i + 0.5) * (x1 - x0) / nx, y0 + (j + 0.5) * (y1 - y0) / ny) for i in range(nx) for j in range(ny)]
        return out

    def _cell_rect(self, k, kind, rect):
        """The part of a room's rectangle that has a floor on level k: None under a lift, short of the flights in a stair hall."""
        if kind == "lift" and k < self.n:
            return None
        if kind != K_STAIR or not k:
            return rect
        frame = self.stair_at((rect[0] + rect[1]) / 2, (rect[2] + rect[3]) / 2)
        if not self.flight_up(frame.spec, k - 1):
            return rect
        corners = [frame.local(x, y) for x in rect[:2] for y in rect[2:]]
        us, vs = [c[0] for c in corners], [c[1] for c in corners]
        x, y = frame.rect((min(us), max(us)), (min(vs), frame.first))
        return (*x, *y)

    def ground_slab_foot(self):
        """The underside of the first floor's slab: it reaches down to the ground."""
        return 0.0

    def _floor_cells(self, k, rooms, region, lights, top):
        """A slab under every room's part of the region, with its ceiling's lights."""
        z = self.floor_z(k)
        bottom = self.ground_slab_foot() if k == 0 else z - (self.rise - self.ceiling)
        for _, kind, x0, x1, y0, y1 in rooms:
            for area in region:
                piece = (max(x0, area[0]), min(x1, area[1]), max(y0, area[2]), min(y1, area[3]))
                if piece[1] - piece[0] < 1e-3 or piece[3] - piece[2] < 1e-3:
                    continue
                piece = self._cell_rect(k, kind, piece)
                if piece is None:
                    continue
                x, y = bo.shrink(piece, region, self.outer_thickness / 2)
                here = self._fitting(lights, x, y)
                self.levels[k].cell(x, y, (bottom, z), top(kind), self.colours["ceiling"], here, self.colours)

    @staticmethod
    def _within(middle, span, size):
        """A light's middle moved just far enough for all of the panel to lie in its slab."""
        edge = size / 2 + 0.01
        return min(max(middle, span[0] + edge), span[1] - edge)

    def _fitting(self, lights, x, y):
        """The lights of a slab x by y, each moved inside it; none where the slab is smaller than a panel."""
        wide, deep = bp.LIGHT_SIZE
        if x[1] - x[0] <= wide + 0.02 or y[1] - y[0] <= deep + 0.02:
            return []
        return [(self._within(a, x, wide), self._within(b, y, deep)) for a, b in lights if x[0] < a < x[1] and y[0] < b < y[1]]

    def floors(self, k):
        """The floor of level k with the ceiling of the storey below on its underside, and the roof of what stops below it."""
        lights = self._lights(k - 1) if k else []
        if k < self.n:
            own = [room for room in self.rooms(k) if room[1] not in self.plan.get("open", ())]
            self._floor_cells(k, own, self.footprint(k), lights, lambda kind: self.style["floor"][kind])
        if k:
            bare = bo.difference(self.footprint(k - 1), self.footprint(k))
            self._floor_cells(k, self.rooms(k - 1), bare, lights, lambda kind: self.colours["roof"])

    def _stair_windows(self, k, below):
        """[(side, opening)] of the windows half a storey up behind the half landings."""
        spec = self.style.get("stair_window")
        out = []
        for frame in self.frames():
            if not spec or not self.flight_up(frame.spec, k - 1):
                continue
            u0, u1, _ = self.hall(frame)
            x, y = frame.plan((u0 + u1) / 2, frame.back)
            for seg in below:
                along, across = (x, y) if seg.axis == "x" else (y, x)
                if abs(across - seg.line) < 1e-6 and seg.a < along < seg.b:
                    out.append((self.side(seg), (K_WINDOW, along, spec[K_WIDTH], self.ceiling + 0.06, spec[K_HEIGHT])))
        return out

    def _band_wall(self, k, seg, outlines, holes):
        """One stretch of the outside wall between two storeys, with the stair windows in it."""
        outline, under = outlines
        z = self.floor_z(k)
        below, body = z - self.rise, self.levels[k]
        look = self.skin(seg, level=z - 0.03)
        self._wall(body, min(k, self.n - 1), (seg.axis, seg.line, self.outer_thickness), bo.span(seg, outline, self.outer_thickness / 2), (z - (self.rise - self.ceiling), z),
                   [self._hole(o, below) for o in holes], dado=False, skin=(look, seg) if look else None,
                   under=None if seg in under else self.colours["ceiling"], out=seg.out)
        stone = self.style.get("stair_window", {}).get("stone", False)
        for o in holes:
            self._window(body, seg, o, below, sill_stone=stone)

    def band(self, k):
        """What is between the ceiling of storey k-1 and floor k: the outside wall, the stair windows, the band course and the walls of the shafts."""
        z = self.floor_z(k)
        body = self.levels[k]
        height = (z - (self.rise - self.ceiling), z)
        under, over = self.outline(k - 1), self.outline(k)
        # a stretch of the lower outline that a longer one above runs along (the back wall either side of a wing) is that one's
        outline = [s for s in under if s in over or not bo.covered(s, over)] + [s for s in over if not bo.covered(s, under)]
        windows = self._stair_windows(k, under)
        for seg in outline:
            self._band_wall(k, seg, (outline, under), [o for side, o in windows if side == self.side(seg) and seg.a < o[1] < seg.b])
        if self.style.get("course"):
            self._course(body, z, 0.14 if k == self.n else 0.05)
        self.stair_liners(k, height, outline)
        if k < self.n:
            self.lift_liners(k, height)
            if self.style.get(K_PIERS):
                self._piers(k, (height[0], z + self.ceiling))
            self._downpipes(k, (height[0], z + self.ceiling))

    def _course(self, body, z, pipe_gap):
        """The pale band round the building at a floor's height, broken where a downpipe passes."""
        spec = self.style["course"]
        half, out = self.outer_thickness / 2, spec[K_DEPTH]
        rows = (z - spec[K_HEIGHT] + 0.04, z + 0.04)
        w, d = self.width, self.depth
        trim = self.colours["trim"]
        body.box((-half - out, w + half + out), (-half - out, -half + 0.02), rows, trim)
        gaps = [(x - pipe_gap, x + pipe_gap) for x in self.plan["roof"][K_SCUPPERS]]
        for a, b in bp.stretches(-half - out, w + half + out, gaps):
            body.box((a, b), (d + half - 0.02, d + half + out), rows, trim)
        body.box((-half - out, -half + 0.02), (-half + 0.02, d + half - 0.02), rows, trim)
        body.box((w + half - 0.02, w + half + out), (-half + 0.02, d + half - 0.02), rows, trim)

    # ----- piers ----------------------------------------------------------------------------------------------------
    @staticmethod
    def _runs(bays):
        """(middle, width) of bays, grouped where they stand close together."""
        runs = []
        for u, w in bays:
            if runs and u - w / 2 - (runs[-1][-1][0] + runs[-1][-1][1] / 2) < 1.2:
                runs[-1].append((u, w))
            else:
                runs.append([(u, w)])
        return runs

    def bay_places(self, side):
        """The middles of the piers between bays that are close together, and at both ends of each run of them."""
        out = set()
        for k in range(self.n):
            bays = sorted((o[1], o[2]) for o in self.plan_of(k)[K_OUTER].get(side, []) if o[0] == "bay")
            runs = self._runs(bays)
            for run in (r for r in runs if len(r) > 1):
                gap = run[1][0] - run[1][1] / 2 - run[0][0] - run[0][1] / 2
                out.add(round(run[0][0] - run[0][1] / 2 - gap / 2, 3))
                out.update(round(u + w / 2 + gap / 2, 3) for u, w in run)
        return sorted(out)

    def _taken(self, opening):
        """What of a side an outside opening keeps piers off: (u0, u1) with its sill, canopy, landing or portal."""
        kind = opening[0]
        if kind in (K_WINDOW, "bay"):
            u, half = opening[1], opening[2] / 2 + 0.06
        elif kind == K_ENTRANCE:
            u, half = opening[1], self.style[K_ENTRANCE]["landing"] / 2
        else:
            u, half = u_of(opening), self._clear(opening) / 2 + 0.44
        return u - half, u + half

    def kept_clear(self, side):
        out = [self._taken(o) for k in range(self.n) for o in self.plan_of(k)[K_OUTER].get(side, [])]
        if side == "back":
            spec = self.style["stair_window"]
            for frame in self.frames():
                middle = sum(self.hall(frame)[:2]) / 2
                out.append((middle - spec[K_WIDTH] / 2, middle + spec[K_WIDTH] / 2))
            out += [(x - 0.14, x + 0.14) for x in self.plan["roof"][K_SCUPPERS]]
        return out

    def house_corners(self, side):
        """Where a stair house on the roof turns a corner along an outside wall: a pier runs up there."""
        out, half, wide = [], self.outer_thickness / 2, self.style[K_PIERS][K_WIDTH]
        for x0, x1, y0, _ in (s["hall"] for s in self.plan[K_STAIRS] if s["roof"]):
            if side == "back":
                out += [x for x, inner in ((x0 - half + wide / 2, x0 - half > 0), (x1 + half - wide / 2, x1 + half < self.width)) if inner]
            elif (side == "west" and x0 <= 0) or (side == "east" and x1 >= self.width):
                out.append(y0 - half + wide / 2)
        return out

    @staticmethod
    def _is_clear(span, clear):
        return not any(span[0] < c[1] and c[0] < span[1] for c in clear)

    def _free(self, ideal, wide, points, clear):
        """The place nearest `ideal` where a pier stands clear of openings and of other piers, or None."""
        for step in range(25):
            for u in (ideal + step * 0.05, ideal - step * 0.05):
                if self._is_clear((u - wide / 2 - 0.02, u + wide / 2 + 0.02), clear) and all(abs(u - p) >= 2 * wide for p in points):
                    return u
        return None

    def _space_out(self, points, spec, clear):
        """Adds piers until no bay is wider than the style's spacing."""
        marks = sorted(points)
        for a, b in zip(marks, marks[1:]):
            n = math.ceil((b - a) / spec["spacing"])
            for i in range(1, n):
                u = self._free(a + (b - a) * i / n, spec[K_WIDTH], points, clear)
                if u is not None:
                    points.append(u)

    def pier_spans(self, side):
        """(u0, u1) of every pier on a side: the two corners, the bay lines, and more so that no bay is wider than the style's spacing."""
        spec = self.style[K_PIERS]
        wide, deep, half = spec[K_WIDTH], spec[K_DEPTH], self.outer_thickness / 2
        end = (self.width if side in (K_FRONT, "back") else self.depth) + half
        if side in (K_FRONT, "back"):                                   # these run over the corner; the sides butt against them
            corners = [(-half - deep, -half + wide), (end - wide, end + deep)]
        else:
            corners = [(-half, -half + wide), (end - wide, end)]
        points = [-half + wide / 2, end - wide / 2]
        for u in [*self.house_corners(side), *self.bay_places(side)]:
            if all(abs(u - p) >= 1.2 * wide for p in points):
                points.append(u)
        self._space_out(points, spec, self.kept_clear(side))
        return corners + [(u - wide / 2, u + wide / 2) for u in sorted(points)[1:-1]]

    def _face(self, seg):
        """Local axes on an outside wall's face, a along the wall from the plan's origin, b outwards."""
        return bp.Local(at(seg.axis, seg.line, 0.0, seg.out * self.outer_thickness / 2), ALONG[seg.axis][0], outward(seg))

    def _side_face(self, side):
        return self._face(next(s for s in self.outline(0) if self.side(s) == side))

    def _housed(self, side, span):
        """Whether a pier stands on a stair house."""
        half = self.outer_thickness / 2
        for x0, x1, y0, _ in (s["hall"] for s in self.plan[K_STAIRS] if s["roof"]):
            if side == "back" and span[1] > x0 - half + 0.05 and span[0] < x1 + half:
                return True
            if ((side == "west" and x0 <= 0) or (side == "east" and x1 >= self.width)) and span[0] > y0 - half - 0.05:
                return True
        return False

    def _piers(self, level, z, house=None):
        """The piers over the heights z, in the node of `level`; on a stair house they run up to `house`."""
        spec = self.style[K_PIERS]
        for side in (K_FRONT, "back", "west", "east"):
            loc = self._side_face(side)
            for span in self.pier_spans(side):
                top = house if house and self._housed(side, span) else z[1]
                loc.box(self.levels[level], span, (0.0, spec[K_DEPTH]), (z[0], top), self.colours["wall"])

    # ----- rain water -----------------------------------------------------------------------------------------------
    def _downpipes(self, level, z):
        """The pipe under every scupper over the heights z, strapped to the back wall."""
        if not self.plan["roof"][K_SCUPPERS]:
            return
        loc = self._side_face("back")
        steel = self.colours[K_HARDWARE]
        for x in self.plan["roof"][K_SCUPPERS]:
            loc.box(self.levels[level], (x - 0.04, x + 0.04), (0.004, 0.084), z, steel)
            for k in range(int((z[1] - z[0]) / 1.5) + 1):
                low = z[0] + 0.5 + 1.5 * k
                if low + 0.04 < z[1]:
                    loc.box(self.levels[level], (x - 0.075, x + 0.075), (0.0, 0.1), (low, low + 0.035), steel)

    def _hoppers(self, body, deck):
        """The scupper through the parapet and the hopper head that catches it."""
        steel = self.colours[K_HARDWARE]
        for x in self.plan["roof"][K_SCUPPERS]:
            body.box((x - 0.1, x + 0.1), (self.depth - 0.22, self.depth + 0.27), (deck + 0.003, deck + 0.12), steel)
            self._side_face("back").box(body, (x - 0.13, x + 0.13), (0.004, 0.19), (deck - 0.3, deck), steel)

    def _shoes(self):
        """A downpipe's foot: out over the plinth and down to the ground."""
        high = self.style[K_PLINTH][K_HEIGHT]
        for x in self.plan["roof"][K_SCUPPERS]:
            loc = self._side_face("back")
            loc.box(self.root, (x - 0.042, x + 0.042), (0.004, 0.13), (high, high + 0.09), self.colours[K_HARDWARE])
            loc.box(self.root, (x - 0.04, x + 0.04), (0.046, 0.126), (0.03, high), self.colours[K_HARDWARE])

    # ----- the roof -------------------------------------------------------------------------------------------------
    def _house_walls(self, body, frame, door):
        """The stair house's four walls with the doorway in the one on the entry side; returns its rectangle and its door's run."""
        deck = self.floor_z(self.n)
        half = self.outer_thickness / 2
        x0, x1, y0, y1 = frame.spec["hall"]
        inside = self.style[K_INSIDE][K_STAIR]
        axis = "x" if frame.dv[1] else "y"
        if axis == "x":
            line = y0 if frame.dv[1] > 0 else y1
        else:
            line = x0 if frame.dv[0] > 0 else x1

        def paint(normal, centre):
            x, y = centre[0] + normal[0] * 0.05, centre[1] + normal[1] * 0.05
            return inside if x0 + half - 0.01 < x < x1 - half + 0.01 and y0 + half - 0.01 < y < y1 - half + 0.01 else self.colours["wall"]

        rows = (deck, deck + self.plan["roof"].get("house", self.ceiling))
        a, b, lo, hi = self._hole(door, deck)
        a, b = sorted(frame.local(*at(axis, line, u))[0] for u in (a, b))
        cuts = ((), (line,), ()) if axis == "x" else ((line,), (), ())

        def wall(u, v, z, split=((), (), ())):
            body.box(*frame.rect(u, v), z, paint, cuts=split)

        front = (frame.entry - half, frame.entry + half)
        for u in ((frame.u0 - half, a), (b, frame.u1 + half)):
            wall(u, front, rows, cuts)
        wall((a, b), front, (hi, rows[1]), cuts)
        wall((frame.u0 - half, frame.u1 + half), (frame.back - half, frame.back + half), rows)
        for u in ((frame.u0 - half, frame.u0 + half), (frame.u1 - half, frame.u1 + half)):
            wall(u, (frame.entry + half, frame.back - half), rows)
        return (x0 - half, x1 + half, y0 - half, y1 + half), (axis, line, self.outer_thickness), lo

    def _house(self, frame, gaps):
        """The stair house on the roof: walls, a door out onto the deck and its own roof."""
        body = self.levels[self.n]
        leaf, u, hinge = self.plan["roof"]["door"]
        way = -(frame.dv[0] + frame.dv[1])
        door = (K_DOOR, leaf, u, way, hinge, 0)
        rect, run, lo = self._house_walls(body, frame, door)
        self._door(body, self.n, run, door, lo)
        x, y = rect[:2], rect[2:]
        self._house_roof(body, x, y, self.floor_z(self.n) + self.plan["roof"].get("house", self.ceiling))
        half = self.outer_thickness / 2
        for seg in self.outline(self.n - 1):
            span, across = (x, y) if seg.axis == "x" else (y, x)
            if any(abs(seg.line - (edge + push)) < 1e-6 for edge, push in zip(across, (half, -half))):
                gaps.setdefault((seg.axis, seg.line), []).append(span)

    def _house_roof(self, body, x, y, z):
        out = self.style["roof"]["cap_out"]
        body.box(x, y, (z, z + 0.22), self.colours["wall"])
        body.box((x[0] - out, x[1] + out), (y[0] - out, y[1] + out), (z + 0.22, z + 0.34), self.colours["trim"])
        body.box((x[0] + 0.2, x[1] - 0.2), (y[0] + 0.2, y[1] - 0.2), (z + 0.34, z + 0.38), self.colours["roof"])

    def _parapet(self, k, gaps):
        """The parapet round the part of storey k-1 that has nothing on it."""
        below, above = self.outline(k - 1), self.outline(k)
        half = self.outer_thickness / 2
        edges = []
        for seg in below:
            taken = list(gaps.get((seg.axis, seg.line), []))
            taken += [(s.a - half, s.b + half) for s in above if (s.axis, s.line, s.out) == (seg.axis, seg.line, seg.out)]
            edges.append((seg.axis, seg.line, bo.span(seg, below, half), taken))
        spec = dict(self.style["roof"], wall=self.outer_thickness)
        bp.ROOFS[spec["type"]](self.levels[k], edges, self.floor_z(k), spec, self.colours)

    def roof(self):
        n = self.n
        body, deck = self.levels[n], self.floor_z(n)
        self.floors(n)
        self.band(n)
        gaps = {}
        for frame in self.frames():
            if frame.spec["roof"]:
                self._house(frame, gaps)
                self.stair(n, frame)
        if self.style.get("hip"):
            self.hip_roof()
        else:
            self._parapet(n, gaps)
        low = deck - (self.rise - self.ceiling)
        if self.style.get(K_PIERS):
            self._piers(n, (low, deck + self.style["roof"][K_HEIGHT]), deck + self.ceiling + 0.22)
        self._downpipes(n, (low, deck - 0.3))
        self._hoppers(body, deck)
        self._on_the_roof(body, deck)
        if "slot" in self.plan["roof"]:                                  # none on a roof nobody can walk on
            x, y = self.plan["roof"]["slot"]
            self._slot("Roof", (x, y, deck), (2.0, 2.0, 2.0))

    def _on_the_roof(self, body, deck):
        spec = self.plan["roof"]
        for x, y in spec["units"]:
            bp.roof_unit(body, x, y, deck, self.colours)
        if "plant" in spec:
            x0, x1, y0, y1, height, mark = spec["plant"]
            bf.plant_room(body, (x0, x1), (y0, y1), deck, height, (mark[0], deck + mark[1], mark[2]) if mark else None, self.colours)
        if "pad" in spec:
            bf.helipad(body, *spec["pad"], deck, self.colours)

    def lower_roofs(self):
        """Parapets and plant on the roofs of wings that stop below the top."""
        for k in range(1, self.n):
            if not bo.difference(self.footprint(k - 1), self.footprint(k)):
                continue
            self._parapet(k, {})
            for x, y in self.plan.get("decks", {}).get(k, {}).get("units", []):
                bp.roof_unit(self.levels[k], x, y, self.floor_z(k), self.colours)

    # ----- the ground -----------------------------------------------------------------------------------------------
    def foundation(self):
        """Under and round the first floor: the footing, the plinth, and the way up to every outside door."""
        half = self.outer_thickness / 2 + STEP_OUT
        top = self.plan[K_GROUND]
        stone, inner = self.colours[K_PLINTH], self.outer_thickness / 2
        area, outline = self.footprint(0), self.outline(0)
        for rect in self.footing_rects():
            self.root.box(*bo.shrink(rect, area, -half), (-FOUNDATION, 0.0), stone)
        if self.theatre_spec():
            self.pit_walls()
        for seg in outline:
            if self.in_pit_wall(seg):
                continue
            along = (seg.a - half, seg.b + half) if seg.axis == "x" else (seg.a + inner, seg.b - inner)
            across = (seg.line - half, seg.line + inner) if seg.out < 0 else (seg.line - inner, seg.line + half)
            x, y = (along, across) if seg.axis == "x" else (across, along)
            self.root.box(x, y, (0.0, top), stone)
        self._plinth()
        self._shoes()
        if "porch" in self.plan:
            self.porch()
        for seg in outline:
            for o in self.openings(0, seg):
                self._way_up(seg, o)

    def _way_up(self, seg, opening):
        kind = opening[0]
        canopies = self.style.get("canopies", {})
        name = {K_ENTRANCE: "MainDoor", K_SLIDING: opening[4] if kind == K_SLIDING else None}.get(kind)
        if kind == K_SUNK:
            self.well(seg, u_of(opening))
        elif kind == K_ENTRANCE and "porch" in self.plan:
            return
        elif name in canopies:
            self._apron(seg, opening[1], canopies[name])
        elif kind == K_ENTRANCE:
            self._ramp(seg, opening[1], self.style[K_ENTRANCE]["landing"])
        elif kind == K_SLIDING:
            self._ramp(seg, opening[1], opening[2] + 1.6)
        elif kind in HINGED:
            self._step(seg, opening[2])

    def _apron(self, seg, u, canopy):
        """Concrete at floor level under the whole of a canopy and a little past it, falling to the ground at 1 in 12 round its open edges."""
        top, stone = self.plan[K_GROUND], self.colours[K_PLINTH]
        loc = self._outside(seg, u)
        half, deep, fall = canopy[0] / 2 + 0.4, canopy[1] + 0.2, 12 * top
        loops = [[loc.at(-wide, 0.0, z), loc.at(wide, 0.0, z), loc.at(wide, out, z), loc.at(-wide, out, z)]
                 for wide, out, z in ((half + fall, deep + fall, 0.0), (half, deep, top))]
        self.root.closed_loft(loops, stone)

    def _doorways(self, seg):
        """(u0, u1) of the plinth's breaks on a stretch: the outside doors and the portal."""
        out = []
        for o in self.openings(0, seg):
            if o[0] == K_ENTRANCE:
                spec = self.style[K_ENTRANCE]
                half = spec[K_OPENING] / 2 + spec.get("pier", 0.0)
                out.append((o[1] - half, o[1] + half))
            elif o[0] in (*HINGED, K_SLIDING):
                half = o[2] + 0.05 if o[0] == K_SLIDING else self._clear(o) / 2 + 0.12    # a sliding leaf parks past the jamb
                out.append((u_of(o) - half, u_of(o) + half))
        return out

    def _wraps(self, seg, proud):
        """(start, end, the stretches round the piers) of the plinth along a stretch of wall."""
        long, half = seg.axis == "x", self.outer_thickness / 2
        start, end = seg.a - half, seg.b + half
        lo, hi = (start - proud, end + proud) if long else (start, end)
        if long:                                        # in an inside corner it starts at the face of the other wall
            outline = self.outline(0)
            lo = seg.a + half + proud if bo.concave(seg, outline, seg.a) else lo
            hi = seg.b - half - proud if bo.concave(seg, outline, seg.b) else hi
        wraps = []
        for a, b in (self.pier_spans(self.side(seg)) if self.style.get(K_PIERS) else []):
            wraps.append((a if not long and a <= start + 1e-6 else a - proud, b if not long and b >= end - 1e-6 else b + proud))
        return lo, hi, wraps

    def _plinth(self):
        """The band at the foot of the walls, round the piers, broken at the doors."""
        spec = self.style[K_PLINTH]
        proud, top, stone = spec["proud"], spec[K_HEIGHT], self.colours[K_PLINTH]
        floor = self.plan[K_GROUND]
        for seg in self.outline(0):
            loc = self._face(seg)
            lo, hi, wraps = self._wraps(seg, proud)
            for span in wraps:
                loc.box(self.root, span, (0.0, self.style[K_PIERS][K_DEPTH] + proud), (-bp.SUNK / 2, top), stone)
            for a, b in bp.stretches(lo, hi, wraps + self._doorways(seg)):
                loc.box(self.root, (a, b), (0.0, proud), (floor, top), stone)

    def _outside(self, seg, u):
        """Local axes at the plinth's face below a door, b pointing away from the building."""
        return bp.Local(at(seg.axis, seg.line, u, seg.out * (self.outer_thickness / 2 + STEP_OUT)), ALONG[seg.axis][0], outward(seg))

    def _ramp(self, seg, u, width):
        """A landing 1.8 m deep level with the floor and a ramp of 1 in 12 in front of it."""
        top, stone = self.plan[K_GROUND], self.colours[K_PLINTH]
        loc = self._outside(seg, u)
        half = width / 2
        deep = 1.8 - STEP_OUT
        loc.box(self.root, (-half, half), (0.0, deep), (0.0, top), stone)
        if outward(seg) == (0, -1):
            _, y = loc.point(0.0, deep)
            x, _ = loc.point(0.0, 0.0)
            self.root.extrude_x([(y - 12 * top, 0.0), (y, 0.0), (y, top)], x - half, x + half, stone)
            return
        self.root.closed_loft([[loc.at(a, deep + b, z) for b, z in ((0.0, 0.0), (12 * top, 0.0), (0.0, top))] for a in (-half, half)], stone)

    def _step(self, seg, u):
        """A landing outside a side door and one step down from it."""
        top = self.plan[K_GROUND]
        loc = self._outside(seg, u)
        if top > 0.3:
            self.stoop(loc)
            return
        loc.box(self.root, (-1.3, 1.3), (0.0, 1.4), (0.0, top), self.colours[K_PLINTH])
        loc.box(self.root, (-1.3, 1.3), (1.4, 1.75), (0.0, top / 2), self.colours[K_PLINTH])

    # ----- slots ----------------------------------------------------------------------------------------------------
    def _slot(self, name, position, size):
        x, y, z = position
        self.slot(name if name.startswith("Room_") else f"Room_{name}", (x - self.width / 2, y - self.depth / 2, z), size)

    def _slots(self, k):
        z = self.floor_z(k)
        for name, kind, x0, x1, y0, y1 in self.rooms(k):
            if name.endswith("+"):                                  # the rest of an L-shaped room, which has its slot already
                continue
            x, y = bo.shrink((x0, x1, y0, y1), self.footprint(k), self.outer_thickness / 2)
            if self.theatre_spec() and kind == "theatre":
                self.theatre_slots(k)
            elif kind == K_STAIR:
                self.stair_slot(name, k, self.stair_at((x0 + x1) / 2, (y0 + y1) / 2))
            elif kind != "lift" or k == 0:
                self._slot(name, (sum(x) / 2, sum(y) / 2, z), (x[1] - x[0] - self.inner_thickness, y[1] - y[0] - self.inner_thickness, self.ceiling))

    # ----- building it ------------------------------------------------------------------------------------------------
    def build(self):
        self.foundation()
        for k in range(self.n):
            self.floors(k)
            if k:
                self.band(k)
            self.storey(k)
        for lift in self.lift_specs():
            self.car(lift)
        self.lower_roofs()
        self.roof()
        self.extras()

    def _object(self, name, solids, origin, coll, shared=None):
        """A flat-shaded mesh object from plan-space solids, its origin at the plan point `origin`, painted from the palette. shared: a list of
        meshes made so far; one that is the same as this is used again."""
        shift = Vector((self.width / 2, self.depth / 2, 0.0))
        full = common.name_prefix() + name
        points = [Vector(v) - Vector(origin) for v in solids.verts]
        me = self._same_mesh(shared, points, solids)
        if me is None:
            me = self._mesh(full, points, solids)
            if shared is not None:
                shared.append((points, solids.faces, solids.colours, me))
        obj = bpy.data.objects.new(full, me)
        coll.objects.link(obj)
        return obj, Vector(origin) - shift

    @staticmethod
    def _same_mesh(shared, points, solids):
        for other, faces, colours, me in shared or []:
            if len(other) == len(points) and faces == solids.faces and colours == solids.colours and all(
                    (a - b).length < 1e-4 for a, b in zip(other, points)):
                return me
        return None

    @staticmethod
    def _mesh(name, points, solids):
        me = bpy.data.meshes.new(name)
        me.from_pydata(points, [], solids.faces)
        me.update()
        me.materials.append(common.palette_material())
        uv = me.uv_layers.new(name="UVMap").data
        for poly, colour in zip(me.polygons, solids.colours):
            poly.use_smooth = False
            index = common.swatch_index(colour)
            spot = ((index % common.GRID + 0.5) / common.GRID, 1.0 - (index // common.GRID + 0.5) / common.GRID)
            for loop in poly.loop_indices:
                uv[loop].uv = spot
        return me

    def _storey_nodes(self, root, coll, names, shared):
        """The storeys and the roof under the root, each with its walls as a child where they are shared; returns {level: (object, origin)}."""
        nodes = {}
        for k, (name, solids) in enumerate(zip(names, self.levels)):
            origin = (self.width / 2, self.depth / 2, self.floor_z(k))
            # a tower's floors are alike too: share_floors shares their meshes
            obj, where = self._object(name, solids, origin, coll, shared if self.plan.get("share_floors") else None)
            obj.parent, obj.location = root, where
            obj["storey"], obj["storey_name"] = k, "Roof" if k == self.n else f"Floor {k + 1}"
            nodes[k] = (obj, where)
            for part, layer in (("Walls", self.fit), ("Stairs", self.steps)):
                if layer is not self.levels and layer[k].faces:
                    child, _ = self._object(f"{name}_{part}", layer[k], origin, coll, shared)
                    child.parent, child.location = obj, (0.0, 0.0, 0.0)
                    child["fit"] = 1
        return nodes

    def finish(self, collection_name=None):
        self.build()
        coll = common.fresh_collection(collection_name or self.name)
        common.setup_scene()
        pre = common.name_prefix()
        names = [f"Storey{k + 1}" for k in range(self.n)] + ["Roof"]
        self.groups = dict.fromkeys([*names, *self.moving])
        self._retire_stale_roles(pre)
        root, _ = self._object(self.name, self.root, (self.width / 2, self.depth / 2, 0.0), coll)
        shared = [] if self.plan.get(K_SHARE) else None
        nodes = self._storey_nodes(root, coll, names, shared)          # parent key -> (object, where its origin is in the model)
        parts = {}
        for role, m in sorted(self.moving.items(), key=lambda item: isinstance(item[1][K_PARENT], str)):
            obj, where = self._object(role, m[K_SOLIDS], m[K_PIVOT], coll, shared)
            parent, origin = nodes[m[K_PARENT]]
            obj.parent, obj.location = parent, where - origin
            nodes[role] = (obj, where)
            parts[role] = {"kind": m["kind"], "axis": m["axis"], K_PIVOT: [round(v, 4) for v in where], K_LIMIT: round(m[K_LIMIT], 4), "rest": 0.0}
        reg = {"parts": parts, "slots": {}}
        self._place_slots(root, coll, pre, reg)
        props_lib.INTERACTIONS[self.name] = reg
        self.groups = {}
        return root, coll
