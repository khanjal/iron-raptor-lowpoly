"""Electric lamps for any building: five fixtures, each a node of its own with a light marker, and one switch for each room.

    lamps = building_lamps.Lamps()
    lamps.add("Kitchen", "dome", (x, y, ceiling), switch=(x, y, 1.2), switch_face="+x")       # one call a lamp
    lamps.add("Kitchen", "strip", (x, y, z), "+x", length=1.6)               # on a wall that looks towards +x
    lamps.place(coll, root, INTERACTIONS[name], walls=storey, ceiling=roof)  # once INTERACTIONS[name] is written

A building of several storeys passes storey=2 and up to add(), and gives place() one (floor height, walls node, ceiling node) a storey,
bottom first: lamps.place(coll, root, reg, storeys=[(0.3, storey1, storey2), (3.4, storey2, roof)]). Each storey's nodes hang under its
own two nodes, so that a hidden storey takes them along. Rooms are told apart by (storey, name): storey 1 keeps the plain names and a
higher storey's end in _Storey2, as its storey node is called (Lamp_Hall_Storey2, Lamp_Switches_Storey2).

The place is the point on the ceiling or wall the lamp is fixed to, and `face` the way it looks: "down" (a ceiling), "+x", "-x", "+y" or
"-y". Kinds: dome, caged, strip, wall (a porch lamp), pendant (ceilings only). Nodes are Lamp_<Room>, markers Light_<Room> and
Switch_<Room>; a room with several lamps numbers them and they share its switch. A Lamp_ node is the lens alone, a part of kind `lamp`
that its light marker names, as on the emergency lights: modelled unlit, lit by the game. Housings, cages, rods and shades are one static
node each for the ceiling and the walls (Lamp_Housings_Ceiling, Lamp_Housings_Walls), so that they never glow.

A wall of round logs has no flat face: mount=depth (how far the logs fall back behind the point, to a little inside the wall) puts a
wooden block behind the lamp, switch_mount=depth one behind the switch, so that no edge shows a gap.

A room's switch is drawn: a US wall plate with one toggle, or with switch_box=True a metal surface box for block and log walls, both fixed
at the point given (the plate's middle, on the wall) and looking `switch_face`. All of a building's are one static node, Lamp_Switches, and
the Switch_ marker is on the front of its toggle. Place it 1.2 m over the floor, on the latch side of the room's door, 0.10 to 0.30 m from
the frame, on the wall one reaches for coming in, never behind the open leaf."""
import math

import bpy
from mathutils import Vector

import big_building
import big_parts as bp
import common

SINK = 0.002                  # m: a lamp's back sinks this far into the face it is fixed on
BODY, IRON, LENS = "paint_white", "metal_dark", "lamp_shade"
METAL = "metal_galv"
SKIN = 0.001                  # m: a switch's back sinks this far into its wall
WOOD = "wood_dark"            # the mounting blocks on log walls
LIP = 0.015                   # m: how far a mounting block reaches past the back it carries
FACES = {"down": ((1, 0, 0), (0, 1, 0), (0, 0, -1)),          # (across, up, out of the surface)
         "+x": ((0, 1, 0), (0, 0, 1), (1, 0, 0)), "-x": ((0, -1, 0), (0, 0, 1), (-1, 0, 0)),
         "+y": ((-1, 0, 0), (0, 0, 1), (0, 1, 0)), "-y": ((1, 0, 0), (0, 0, 1), (0, -1, 0))}
DROP = 0.5                    # m: a pendant's ceiling to the mouth of its shade
STRIP = 1.2


class Fixture:
    """The solids of one lamp, in its own frame: u across the face, v up it, n out of it, from the point it is fixed to. What is painted
    as a lens goes into `lens`, the rest into `body`."""

    def __init__(self, face, scale=1.0, drop=None):
        self.axes = [Vector(a) for a in FACES[face]]
        self.scale, self.drop = scale, drop or DROP
        self.body, self.lens = bp.Solids(), bp.Solids()

    def at(self, u, v, n):
        across, up, out = self.axes
        return (across * u + up * v + out * n) * self.scale

    def soup(self, colour):
        return self.lens if colour == LENS else self.body

    def box(self, u, v, n, colour):
        a, b = self.at(u[0], v[0], n[0]), self.at(u[1], v[1], n[1])
        self.soup(colour).box(*[tuple(sorted(pair)) for pair in zip(a, b)], colour)

    def turned(self, sides, rows, colour):
        """A round body: rows = [(n, radius)]."""
        turns = [math.tau * i / sides for i in range(sides)]
        self.soup(colour).closed_loft([[self.at(r * math.cos(t), r * math.sin(t), n) for t in turns] for n, r in rows], colour)

    def strap(self, outline, half, colour, upright=False):
        """A flat strap bent to `outline` [(along, n)], `half` its half width; along u, or along v if upright."""
        def point(along, side, n):
            return self.at(side, along, n) if upright else self.at(along, side, n)
        self.soup(colour).closed_loft([[point(a, side, n) for a, n in outline] for side in (-half, half)], colour)


def u_strap(leg, top):
    """The outline of a U-shaped cage bar whose legs stand `leg` from the middle and whose crown is `top` out."""
    inner, low = leg - 0.013, 0.012
    return [(-leg, low), (-inner, low), (-inner, top - 0.012), (inner, top - 0.012), (inner, low), (leg, low), (leg, top), (-leg, top)]


def dome(lamp, _length):
    lamp.turned(12, [(-SINK, 0.16), (0.024, 0.16)], BODY)
    lamp.turned(12, [(0.02, 0.143), (0.065, 0.118), (0.09, 0.06)], LENS)


def caged(lamp, _length):
    lamp.turned(6, [(-SINK, 0.09), (0.022, 0.09)], IRON)
    lamp.turned(6, [(0.018, 0.055), (0.078, 0.05), (0.11, 0.025)], LENS)
    lamp.strap(u_strap(0.075, 0.141), 0.006, IRON)
    lamp.strap(u_strap(0.074, 0.139), 0.0055, IRON, upright=True)


def strip(lamp, length):
    half = (length or STRIP) / 2
    lamp.box((-half, half), (-0.055, 0.055), (-SINK, 0.03), BODY)
    lamp.box((-half + 0.025, half - 0.025), (-0.04, 0.04), (0.027, 0.07), LENS)


def wall(lamp, _length):
    lamp.box((-0.07, 0.07), (-0.12, 0.12), (-SINK, 0.02), IRON)
    lamp.box((-0.05, 0.05), (-0.085, 0.055), (0.018, 0.11), LENS)
    lamp.strap([(0.05, 0.016), (0.05, 0.145), (0.062, 0.145), (0.115, 0.016)], 0.08, IRON, upright=True)     # the hood
    lamp.box((-0.057, 0.057), (-0.1, -0.08), (0.016, 0.117), IRON)
    for u in ((-0.054, -0.042), (0.042, 0.054)):
        lamp.box(u, (-0.083, 0.053), (0.104, 0.12), IRON)


def pendant(lamp, _length):
    drop = lamp.drop
    lamp.turned(6, [(-SINK, 0.065), (0.022, 0.065)], IRON)
    lamp.box((-0.008, 0.008), (-0.008, 0.008), (0.018, drop - 0.13), IRON)
    lamp.turned(10, [(drop - 0.14, 0.035), (drop - 0.1, 0.07), (drop, 0.17)], "fabric_green")
    lamp.turned(8, [(drop - 0.004, 0.06), (drop + 0.03, 0.045)], LENS)


#        kind: (its solids, size, how far out its light is (a pendant's: past its drop), range, intensity)
KINDS = {"dome": (dome, 1.0, 0.17, 7.0, 0.1), "caged": (caged, 1.5, 0.31, 7.0, 0.1), "strip": (strip, 1.0, 0.15, 4.0, 0.04),
         "wall": (wall, 1.0, 0.22, 5.0, 0.05), "pendant": (pendant, 1.0, 0.1, 7.0, 0.1)}


def switch_plate(boxed):
    """(its solids in the frame of a fixture, how far out its toggle's front is): a wall plate, or a metal surface box if `boxed`."""
    front = 0.045 if boxed else 0.006
    u, v = (0.0375, 0.06) if boxed else (0.035, 0.0575)

    def draw(switch):
        switch.box((-u, u), (-v, v), (-SKIN, front), METAL if boxed else BODY)
        switch.box((-0.006, 0.006), (-0.014, 0.014), (front - 0.002, front + 0.014), BODY)
    return draw, front + 0.014


def mounting_block(face, body, depth):
    """A wooden block `depth` deep behind the back of `body` (solids in a fixture's frame), a little larger than it, its front flat."""
    block = Fixture(face)
    across, up, out = block.axes
    back = [Vector(v) for v in body.verts if Vector(v).dot(out) < 0]
    wide, high = (max(abs(v.dot(axis)) for v in back) + LIP for axis in (across, up))
    block.box((-wide, wide), (-high, high), (-depth, 0.0), WOOD)
    return block.body


class Lamps:
    """The lamps of one building: add() each, then place() them all."""

    def __init__(self):
        self.rooms = {}           # (storey, room) -> [(kind, where, face, length, mount)]
        self.switches = {}        # (storey, room) -> (where its switch is, the way it looks, whether it is a metal box, mount)

    def add(self, room, kind, at, face="down", switch=None, switch_face=None, switch_box=False, length=None, storey=1, mount=0.0,
            switch_mount=0.0):
        """One lamp of `room` on `storey`. `switch` is where the room's switch is on its wall, given with any one of its lamps together
        with `switch_face`, the way its plate looks; `switch_box` makes it a metal surface box. `length` is a strip's length, or a
        pendant's drop from the ceiling to the mouth of its shade. `mount` and `switch_mount` are the depths of the blocks on log
        walls."""
        if kind == "pendant" and face != "down":
            raise ValueError("a pendant hangs from a ceiling")
        key = (storey, room)
        if any(other[1] == tuple(at) for other in self.rooms.get(key, ())):
            raise ValueError(f"two lamps of {room} on storey {storey} at the same point {tuple(at)}")
        if switch is not None:
            self._switch_at(key, (tuple(switch), switch_face, switch_box, switch_mount))
        self.rooms.setdefault(key, []).append((kind, tuple(at), face, length, mount))

    def _switch_at(self, key, switch):
        storey, room = key
        if switch[1] not in FACES:
            raise ValueError(f"the switch of {room} needs switch_face, the way its plate looks: one of {', '.join(FACES)}")
        if self.switches.setdefault(key, switch) != switch:
            raise ValueError(f"{room} on storey {storey} already has another switch at {self.switches[key][0]}")

    def place(self, coll, root, reg, walls=None, ceiling=None, storeys=None):
        """Make the nodes (ceiling lamps under `ceiling`, the others under `walls`) and the markers (under `root`), and add the lamps'
        `parts`, `emitters` and `traits` to `reg`, the building's entry for interactions.json. A building of several storeys gives
        `storeys` instead: [(floor height, walls node, ceiling node)], bottom first."""
        levels = storeys or [(None, walls, ceiling)]
        self._check(levels)
        reg.setdefault("parts", {})
        reg.setdefault("emitters", {})
        statics, plates = {}, {}          # node name -> (parent, its solids in the root's space)
        for (storey, room), lamps in self.rooms.items():
            suffix = "" if storey == 1 else f"_Storey{storey}"
            _, on_walls, on_ceiling = levels[storey - 1]
            names = [room + suffix] if len(lamps) == 1 else [f"{room}{suffix}_{n}" for n in range(1, len(lamps) + 1)]
            for name, lamp in zip(names, lamps):
                face = lamp[2]
                side, under = ("Ceiling", on_ceiling or root) if face == "down" else ("Walls", on_walls or root)
                body = statics.setdefault(f"Lamp_Housings_{side}{suffix}", (under, bp.Solids()))[1]
                self._lamp(coll, root, reg, name, lamp, under, body)
            soup = plates.setdefault(f"Lamp_Switches{suffix}", (on_walls or root, bp.Solids()))[1]
            front = self._switch(soup, *self.switches[storey, room])
            self._marker(coll, root, reg, f"Switch_{room}{suffix}", front, kind="switch", controls=names, action="toggle",
                         by=["human", "alien"])
        for name, (under, soup) in [*statics.items(), *plates.items()]:
            self._static(coll, name, soup, under, root)
        reg["traits"] = sorted({*reg.get("traits", ()), "blackout", "power"})

    def _check(self, levels):
        """Every room has a switch and a storey, and what it has lies between that storey's floor and the next."""
        for (storey, room), lamps in self.rooms.items():
            if (storey, room) not in self.switches:
                raise ValueError(f"room {room} on storey {storey} has no switch")
            if not 1 <= storey <= len(levels):
                raise ValueError(f"room {room} is on storey {storey}: place() was given {len(levels)}")
            floor = levels[storey - 1][0]
            top = levels[storey][0] if storey < len(levels) else math.inf
            heights = [lamp[1][2] for lamp in lamps] + [self.switches[storey, room][0][2]]
            if floor is not None and not all(floor < z <= top for z in heights):
                raise ValueError(f"something of {room} is not on storey {storey}, between {floor} and {top} m: {heights}")

    def _lamp(self, coll, root, reg, name, lamp, under, housing):
        """Make one lamp's lens node under `under` and its light, add its housing to `housing` and its part and marker to `reg`."""
        kind, at, face, length, mount = lamp
        draw, scale, out, reach, strength = KINDS[kind]
        fixture = Fixture(face, scale, length if kind == "pendant" else None)
        draw(fixture, length)
        if mount:
            self._join(housing, mounting_block(face, fixture.body, mount), at)
        self._join(housing, fixture.body, at)
        self._node(coll, f"Lamp_{name}", fixture.lens, under, Vector(at) - self._origin(under, root))
        far = out + (fixture.drop if kind == "pendant" else 0.0)
        reg["parts"][f"Lamp_{name}"] = {"kind": "lamp", "axis": "x", "pivot": [round(v, 4) for v in at], "limit": 0.0, "rest": 0.0}
        self._marker(coll, root, reg, f"Light_{name}", Vector(at) + fixture.axes[2] * far, kind="light", colour="warm", range=reach,
                     intensity=strength, flicker=False, when="on", shape="point", part=f"Lamp_{name}")

    def _marker(self, coll, root, reg, name, at, **info):
        obj = self._new(coll, name, None)
        obj.empty_display_size = 0.05
        obj.parent, obj.location = root, at
        reg["emitters"][name] = {"position": [round(v, 4) for v in at], **info}

    def _switch(self, soup, at, face, boxed, mount):
        """Draw a switch at `at` into the soup and return the front of its toggle."""
        fixture = Fixture(face)
        draw, front = switch_plate(boxed)
        draw(fixture)
        if mount:
            self._join(soup, mounting_block(face, fixture.body, mount), at)
        self._join(soup, fixture.body, at)
        return Vector(at) + fixture.axes[2] * front

    def _static(self, coll, name, soup, under, root):
        """A node under `under` for solids given in the root's space: no part of its own."""
        origin = self._origin(under, root)
        soup.verts = [tuple(Vector(v) - origin) for v in soup.verts]
        self._node(coll, name, soup, under, Vector())["fit"] = 1

    @staticmethod
    def _join(soup, more, at):
        """Add the solids of `more`, moved to `at`, to the soup."""
        first = len(soup.verts)
        soup.verts.extend(tuple(Vector(v) + Vector(at)) for v in more.verts)
        soup.faces.extend(tuple(first + v for v in face) for face in more.faces)
        soup.colours.extend(more.colours)

    @staticmethod
    def _origin(node, root):
        """Where `node`'s origin is in the root's space (matrices are not up to date while building)."""
        at = Vector()
        while node is not None and node != root:
            at += node.location
            node = node.parent
        return at

    @staticmethod
    def _new(coll, name, data):
        """A new object in `coll`; its name must be free, or Blender would add .001 to it."""
        full = common.name_prefix() + name
        if bpy.data.objects.get(full) is not None:
            raise ValueError(f"there is already a node called {full}: two rooms or lamps share a name")
        obj = bpy.data.objects.new(full, data)
        coll.objects.link(obj)
        return obj

    def _node(self, coll, name, soup, parent, at):
        mesh = big_building.Building._mesh(common.name_prefix() + name, [Vector(v) for v in soup.verts], soup)
        obj = self._new(coll, name, mesh)
        obj.parent, obj.location = parent, at
        return obj
