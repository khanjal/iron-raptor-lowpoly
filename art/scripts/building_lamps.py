"""Electric lamps for any building: five fixtures, each a node of its own with a light marker, and one switch for each room.

    lamps = building_lamps.Lamps()
    lamps.add("Kitchen", "dome", (x, y, ceiling), switch=(x, y, 1.2), switch_face="+x")       # one call a lamp
    lamps.add("Kitchen", "strip", (x, y, z), "+x", length=1.6)               # on a wall that looks towards +x
    lamps.place(coll, root, INTERACTIONS[name], walls=storey, ceiling=roof)  # once INTERACTIONS[name] is written

The place is the point on the ceiling or wall the lamp is fixed to, and `face` the way it looks: "down" (a ceiling), "+x", "-x", "+y" or
"-y". Kinds: dome, caged, strip, wall (a porch lamp), pendant (ceilings only). Nodes are Lamp_<Room>, markers Light_<Room> and
Switch_<Room>; a room with several lamps numbers them and they share its switch. A Lamp_ node is the lens alone, a part of kind `lamp`
that its light marker names, as on the emergency lights: modelled unlit, lit by the game. Housings, cages, rods and shades are one static
node each for the ceiling and the walls (Lamp_Housings_Ceiling, Lamp_Housings_Walls), so that they never glow.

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


class Lamps:
    """The lamps of one building: add() each, then place() them all."""

    def __init__(self):
        self.rooms = {}           # room -> [(kind, where, face, length)]
        self.switches = {}        # room -> (where its switch is, the way it looks, whether it is a metal box)

    def add(self, room, kind, at, face="down", switch=None, switch_face=None, switch_box=False, length=None):
        """One lamp of `room`. `switch` is where the room's switch is on its wall, given with any one of its lamps together with
        `switch_face`, the way its plate looks; `switch_box` makes it a metal surface box. `length` is a strip's length, or a pendant's
        drop from the ceiling to the mouth of its shade."""
        if kind == "pendant" and face != "down":
            raise ValueError("a pendant hangs from a ceiling")
        if switch is not None and switch_face not in FACES:
            raise ValueError(f"the switch of {room} needs switch_face, the way its plate looks: one of {', '.join(FACES)}")
        self.rooms.setdefault(room, []).append((kind, tuple(at), face, length))
        if switch is not None:
            self.switches[room] = (tuple(switch), switch_face, switch_box)

    def place(self, coll, root, reg, walls=None, ceiling=None):
        """Make the nodes (ceiling lamps under `ceiling`, the others under `walls`) and the markers (under `root`), and add the lamps'
        `parts`, `emitters` and `traits` to `reg`, the building's entry for interactions.json."""
        parts, emitters = reg.setdefault("parts", {}), reg.setdefault("emitters", {})
        housings = {}             # "Ceiling" or "Walls" -> (parent, the housings' solids in the root's space)
        plates = bp.Solids()
        for room, lamps in self.rooms.items():
            if room not in self.switches:
                raise ValueError(f"room {room} has no switch")
            names = [room] if len(lamps) == 1 else [f"{room}_{n}" for n in range(1, len(lamps) + 1)]
            for name, lamp in zip(names, lamps):
                face = lamp[2]
                side, under = ("Ceiling", ceiling or root) if face == "down" else ("Walls", walls or root)
                body = housings.setdefault(side, (under, bp.Solids()))[1]
                parts[f"Lamp_{name}"], emitters[f"Light_{name}"] = self._lamp(coll, root, name, lamp, under, body)
                self._marker(coll, root, f"Light_{name}", emitters[f"Light_{name}"]["position"])
            front = self._switch(plates, *self.switches[room])
            emitters[f"Switch_{room}"] = {"position": [round(v, 4) for v in front], "kind": "switch", "controls": names,
                                          "action": "toggle", "by": ["human", "alien"]}
            self._marker(coll, root, f"Switch_{room}", front)
        for side, (under, soup) in housings.items():
            self._static(coll, f"Lamp_Housings_{side}", soup, under, root)
        self._static(coll, "Lamp_Switches", plates, walls or root, root)
        reg["traits"] = sorted({*reg.get("traits", ()), "blackout", "power"})

    def _lamp(self, coll, root, name, lamp, under, housing):
        """Make one lamp's lens node under `under` and add its housing to `housing`; return its part and its light's entry."""
        kind, at, face, length = lamp
        draw, scale, out, reach, strength = KINDS[kind]
        fixture = Fixture(face, scale, length if kind == "pendant" else None)
        draw(fixture, length)
        self._join(housing, fixture.body, at)
        self._node(coll, f"{common.name_prefix()}Lamp_{name}", fixture.lens, under, Vector(at) - self._origin(under, root))
        far = out + (fixture.drop if kind == "pendant" else 0.0)
        part = {"kind": "lamp", "axis": "x", "pivot": [round(v, 4) for v in at], "limit": 0.0, "rest": 0.0}
        light = {"position": [round(v, 4) for v in Vector(at) + fixture.axes[2] * far], "kind": "light", "colour": "warm", "range": reach,
                 "intensity": strength, "flicker": False, "when": "on", "shape": "point", "part": f"Lamp_{name}"}
        return part, light

    @staticmethod
    def _marker(coll, root, name, at):
        obj = bpy.data.objects.new(common.name_prefix() + name, None)
        obj.empty_display_size = 0.05
        coll.objects.link(obj)
        obj.parent, obj.location = root, at

    def _switch(self, soup, at, face, boxed):
        """Draw a switch at `at` into the soup and return the front of its toggle."""
        fixture = Fixture(face)
        draw, front = switch_plate(boxed)
        draw(fixture)
        self._join(soup, fixture.body, at)
        return Vector(at) + fixture.axes[2] * front

    def _static(self, coll, name, soup, under, root):
        """A node under `under` for solids given in the root's space: no part of its own."""
        origin = self._origin(under, root)
        soup.verts = [tuple(Vector(v) - origin) for v in soup.verts]
        self._node(coll, common.name_prefix() + name, soup, under, Vector())["fit"] = 1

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
    def _node(coll, name, soup, parent, at):
        obj = bpy.data.objects.new(name, big_building.Building._mesh(name, [Vector(v) for v in soup.verts], soup))
        coll.objects.link(obj)
        obj.parent, obj.location = parent, at
        return obj
