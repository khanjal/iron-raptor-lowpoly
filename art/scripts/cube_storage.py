"""Small furniture for a workspace: a compact fridge, a low cube shelf, a side cabinet with a record player, a rolling cart, a ladder shelf,
honeycomb wall shelves and an oil-filled heater.

Run:  python art/scripts/cube_storage.py
Front is -Y. What stands has its origin on the floor in the middle of its footprint, the honeycomb shelves at the middle of their back. What
opens is hollow, and each place for things is a slot. Parts tables: docs/assets/briefs/workspace-decor.md.
"""

from math import cos, pi, sin, sqrt
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import cube_lib as cube
from cube_lib import Prop
import fresh_lib as lib
from decor_shapes import rrect, turned
from mathutils import Vector

PIECES, piece = lib.registry()

WHITE, STEEL, IRON, BLACK, WALNUT, OAK, RUBBER = "enamel_white", "metal_galv", "metal_dark", "black", "wood_dark", "wood_light", "rubber"


def _box(p, colour, x, y, z):
    """A box from its extents: (low, high) along each axis."""
    p.box(colour, tuple((a + b) / 2 for a, b in (x, y, z)), tuple(b - a for a, b in (x, y, z)))


def _lead(p, points):
    """A black lead through `points`, a plug with two pins at its last one, lying along -X."""
    lib.sweep(p, BLACK, points, 0.005, n=3)
    x, y, _ = points[-1]
    _box(p, BLACK, (x - 0.035, x + 0.004), (y - 0.012, y + 0.012), (0.0, 0.02))
    for v in (-0.006, 0.006):
        _box(p, STEEL, (x - 0.052, x - 0.032), (y + v - 0.002, y + v + 0.002), (0.008, 0.012))


# ---- compact fridge -----------------------------------------------------------------------------------------------------------------

def _fridge_inside(p, inner, front, back, space):
    """Two wire shelves, five cans and a slot on each level. space: the lowest and highest height inside the lining."""
    levels = (space[0], 0.30, 0.545)
    for z in levels[1:]:                                                                # wire shelves on the lining's ledges
        for y in (front + 0.035, -0.07, 0.03, 0.13, back - 0.05):
            _box(p, STEEL, (-inner, inner), (y - 0.004, y + 0.004), (z - 0.004, z + 0.004))
        for x in (-0.14, 0.0, 0.14):
            _box(p, STEEL, (x - 0.004, x + 0.004), (front + 0.035, back - 0.05), (z - 0.009, z - 0.003))
    for k, (x, y, z, colour) in enumerate(((-0.14, 0.155, 0.304, "label_red"), (-0.065, 0.155, 0.304, "label_blue"), (0.01, 0.155, 0.304, "label_red"),
                                           (0.14, 0.155, 0.549, "food_orange"), (0.065, 0.155, 0.549, "label_blue"))):
        lib.lathe(p, colour, [(z, 0.026), (z + 0.008, 0.032), (z + 0.105, 0.032), (z + 0.118, 0.026 - 0.0002 * k)], centre=(x, y), n=6)
    for name, low, high in (("ShelfLow", levels[0], 0.29), ("ShelfMiddle", 0.304, 0.535), ("ShelfHigh", 0.549, space[1])):
        p.slot(name, (0, 0.008, low), (2 * inner - 0.02, 0.21, high - low - 0.02))          # between the door racks and the cans


@piece("FridgeMini")
def fridge_mini():
    """A rounded compact fridge: a hollow lined body, two shelves with cans, a door with racks that opens to the left."""
    p = Prop("GI_Fridge_Mini_01")
    shell, lining = "trailer_teal", WHITE
    w, h, foot, front, back = 0.48, 0.80, 0.03, -0.185, 0.25
    wall, middle = 0.035, foot + h / 2

    def rim(inset, r):
        return rrect(0, middle, w - 2 * inset, h - 2 * inset, r, 3)

    lib.frame(p, shell, rim(0, 0.06), rim(wall, 0.03), front, back, bevel=0.006, plane="y")
    lib.frame(p, lining, rim(wall - 0.002, 0.03), rim(wall + 0.006, 0.026), front + 0.008, back - 0.01, plane="y")
    lib.prism(p, shell, rim(wall - 0.01, 0.03), back - 0.03, back - 0.006, plane="y")
    lib.prism(p, lining, rim(wall + 0.002, 0.026), back - 0.04, back - 0.029, plane="y")
    inner = w / 2 - wall - 0.004
    for x in (-0.17, 0.17):
        for y in (front + 0.05, back - 0.05):
            lib.pin(p, RUBBER, (x, y), 0.02, 0.0, foot + 0.006, n=8)
    _fridge_inside(p, inner, front, back, (foot + wall + 0.006, foot + h - wall - 0.01))

    _lead(p, [(0.14, back - 0.008, 0.10), (0.14, back + 0.018, 0.085), (0.15, back + 0.02, 0.02), (0.11, back + 0.012, 0.006), (0.02, back + 0.02, 0.006)])

    deep, line = 0.055, front - 0.003                                                   # the door's thickness and its back
    for z in (foot + 0.02, foot + h - 0.02):                                             # a hinge plate under and over the door's corner
        _box(p, STEEL, (-w / 2 + 0.058, -w / 2 + 0.10), (front - 0.002, front + 0.02), (z - 0.012, z + 0.012))
    with p.part("Door", pivot=(-w / 2, line, middle), kind="hinge", axis="z", limit=-110.0):
        lib.prism(p, shell, rim(0, 0.06), line - deep, line, bevel=0.014, plane="y")
        lib.prism(p, lining, rim(wall + 0.014, 0.025), line - 0.002, line + 0.012, plane="y")
        _box(p, STEEL, (-0.17, -0.06), (line - deep - 0.004, line - deep + 0.002), (0.735, 0.753))       # the maker's plate, blank
        half = inner - 0.03
        for z in (0.16, 0.44):                                                           # two racks, a floor and a rail each
            _box(p, STEEL, (-half, half), (line + 0.010, line + 0.075), (z, z + 0.006))
            _box(p, STEEL, (-half, half), (line + 0.068, line + 0.075), (z + 0.045, z + 0.06))
            for x in (-half + 0.004, half - 0.004):
                _box(p, STEEL, (x - 0.004, x + 0.004), (line + 0.010, line + 0.075), (z + 0.003, z + 0.06))
        grip = line - deep - 0.032
        lib.sweep(p, STEEL, [(0.175, line - deep + 0.004, 0.46), (0.175, grip, 0.48), (0.175, grip, 0.66), (0.175, line - deep + 0.004, 0.68)], 0.011, n=6)
    return p


# ---- cube shelf ---------------------------------------------------------------------------------------------------------------------

BOOKS = ("book_red", "fabric_mustard", "book_blue", "paper", "book_green", "terracotta")


def _books(p, x, y, z, colours, tall=0.25, deep=0.17):
    """Books side by side from x on, spines to the front; returns where they end."""
    for k, colour in enumerate(colours):
        thick = 0.026 + 0.009 * ((k * 2) % 3)
        high = tall - 0.022 * ((k * 5) % 4)
        _box(p, colour, (x, x + thick), (y, y + deep), (z, z + high))
        _box(p, "label_white", (x + 0.004, x + thick - 0.004), (y + 0.006, y + deep - 0.004), (z + high - 0.006, z + high + 0.0008))
        x += thick + 0.0008
    return x


@piece("ShelfCube")
def shelf_cube():
    """Two cubes by two: a fabric bin pulls out of each lower one; books and an open cube above."""
    p = Prop("GH_Shelf_Cube_01")
    board, cloth = WHITE, "fabric_grey"
    w, d, side, inner = 0.77, 0.39, 0.038, 0.016
    cell = (w - 2 * side - inner) / 2
    y0, y1 = -d / 2, d / 2
    _box(p, board, (-w / 2, w / 2), (y0, y1), (0, side))
    _box(p, board, (-w / 2, w / 2), (y0, y1), (side + 2 * cell + inner, w))
    for s in (-1, 1):
        edge = sorted((s * w / 2, s * (w / 2 - side)))
        _box(p, board, edge, (y0, y1), (side - 0.001, w - side + 0.001))
    _box(p, board, (-inner / 2, inner / 2), (y0 + 0.002, y1 - 0.002), (side - 0.001, w - side + 0.001))
    level = side + cell
    for s in (-1, 1):
        edge = sorted((s * (inner / 2 - 0.001), s * (w / 2 - side + 0.001)))
        _box(p, board, edge, (y0 + 0.004, y1 - 0.004), (level, level + inner))
        x = s * (inner + cell) / 2
        name = "Left" if s < 0 else "Right"
        half, low, high, thick = cell / 2 - 0.008, side + 0.001, side + cell - 0.02, 0.006
        front = y0 + 0.008
        with p.part(f"Bin{name}", pivot=(x, front, low), kind="slide", axis="y", limit=-0.27):
            _box(p, cloth, (x - half, x + half), (front, y1 - 0.02), (low, low + thick))
            for a, b in ((-half, -half + thick), (half - thick, half)):
                _box(p, cloth, (x + a, x + b), (front, y1 - 0.02), (low + 0.001, high))
            for a, b in ((front, front + thick), (y1 - 0.02 - thick, y1 - 0.02)):
                _box(p, cloth, (x - half + 0.001, x + half - 0.001), (a, b), (low + 0.001, high - 0.0005))
            lib.sweep(p, "leather_brown", [(x - 0.05, front + 0.002, high - 0.07), (x - 0.045, front - 0.018, high - 0.085),
                                           (x + 0.045, front - 0.018, high - 0.085), (x + 0.05, front + 0.002, high - 0.07)], 0.008, n=4)
        p.slot(f"Bin{name}", (x, (front + y1 - 0.02) / 2, low + thick), (2 * half - 0.03, 0.34, 0.28), part=f"Bin{name}")
    end = _books(p, -w / 2 + side + 0.001, y0 + 0.03, level + inner - 0.0005, BOOKS)
    for name, left, right in (("Left", end, -inner / 2), ("Right", inner / 2, w / 2 - side)):                  # beside the books, and the open cube
        p.slot(f"Cube{name}", ((left + right) / 2, 0, level + inner), (right - left - 0.02, 0.36, cell - 0.02))
    p.slot("Top", (0, 0, w), (w - 0.04, d - 0.04, 0.4))
    return p


# ---- side cabinet with a record player ----------------------------------------------------------------------------------------------

def _player(p, top):
    """The record player on the cabinet: plinth, a platter that turns, an arm resting on the record's rim, two knobs."""
    plinth, y = "wood_light", -0.005
    lib.block(p, plinth, (-0.215, y - 0.165, top + 0.012), (0.215, y + 0.165, top + 0.062), cut=0.012)
    for x in (-0.17, 0.17):
        for v in (-0.12, 0.12):
            lib.pin(p, RUBBER, (x, y + v), 0.018, top - 0.001, top + 0.014, n=8)
    deck = top + 0.062
    hub = (-0.045, y)
    lib.pin(p, STEEL, hub, 0.02, deck - 0.002, deck + 0.008, n=8)
    with p.part("Platter", pivot=(*hub, deck), kind="spin", axis="z", limit=360.0):
        lib.lathe(p, IRON, [(deck + 0.006, 0.142), (deck + 0.02, 0.145)], centre=hub, n=20)
        lib.lathe(p, BLACK, [(deck + 0.019, 0.15), (deck + 0.0225, 0.15)], centre=hub, n=20)
        face = cube.Picture(p, 0.4, 0.4, deck + 0.0225, centre=hub, view=(0, 0, 1))
        face.disc("office_dark", 0, 0, 0.118, 16)                                         # the quiet band between two tracks
        face.disc(BLACK, 0, 0, 0.112, 16)
        face.disc("label_red", 0, 0, 0.05, 12)
        face.draw("paper", turned(0, 0.027, 0.045, 0.01))
        lib.pin(p, STEEL, hub, 0.004, deck + 0.02, deck + 0.034, n=6)
    post = (0.165, y + 0.115)
    lib.lathe(p, IRON, [(deck - 0.002, 0.026), (deck + 0.012, 0.024), (deck + 0.018, 0.012), (deck + 0.045, 0.011)], centre=post, n=8)
    arm = deck + 0.039
    lib.sweep(p, STEEL, [(post[0] + 0.006, post[1] + 0.045, arm), (post[0], post[1], arm), (post[0] - 0.012, y - 0.05, arm), (0.085, y - 0.095, arm - 0.006)], 0.005, n=5)
    lib.sweep(p, IRON, [(post[0] + 0.007, post[1] + 0.05, arm), (post[0] + 0.004, post[1] + 0.022, arm)], 0.013, n=6)      # its counterweight
    _box(p, IRON, (0.062, 0.09), (y - 0.108, y - 0.088), (deck + 0.0222, arm - 0.002))
    for v in (-0.10, -0.135):
        lib.pin(p, IRON, (0.18, y + v), 0.011, deck - 0.002, deck + 0.012, n=8)


@piece("TableRecord")
def table_record():
    p = Prop("GH_Table_Record_01")
    w, d, low, high, board = 0.56, 0.40, 0.17, 0.56, 0.02
    y0, y1 = -d / 2, d / 2
    _box(p, WALNUT, (-w / 2, w / 2), (y0, y1), (low, low + board))
    _box(p, WALNUT, (-w / 2, w / 2), (y0, y1), (high - board, high))
    for s in (-1, 1):
        _box(p, WALNUT, sorted((s * w / 2, s * (w / 2 - board))), (y0, y1), (low + board - 0.001, high - board + 0.001))
    _box(p, WALNUT, (0.12, 0.135), (y0 + 0.01, y1 - 0.01), (low + board - 0.001, high - board + 0.001))
    _box(p, WALNUT, (-w / 2 + board - 0.001, w / 2 - board + 0.001), (y1 - 0.016, y1 - 0.004), (low + board - 0.001, high - board + 0.001))
    for sx in (-1, 1):                                                                   # splayed round legs in brass feet
        for sy in (-1, 1):
            head, foot = Vector((sx * 0.20, sy * 0.13, low + 0.004)), Vector((sx * 0.245, sy * 0.165, 0.0))
            knee = head.lerp(foot, 0.82)
            p.loft_rings(OAK, [common.ring_z(q.z, q.x, q.y, r, r, n=6) for q, r in ((head, 0.018), (knee, 0.0125))])
            p.loft_rings("gold", [common.ring_z(q.z, q.x, q.y, r, r, n=6) for q, r in ((knee, 0.0135), (foot, 0.0115))])
    shelf, colours = low + board - 0.0005, ("cloth_red", "navy", "paint_yellow", "trailer_teal", "label_white", "grape_purple", "food_orange", "book_green", "fabric_pink", "denim")
    x = -w / 2 + board + 0.004
    for k in range(20):                                                                   # records in their sleeves, 31.5 cm square
        out = y0 + 0.022 + 0.005 * ((k * 7) % 4)
        _box(p, colours[(k * 3) % len(colours)], (x, x + 0.011), (out, out + 0.315), (shelf, shelf + 0.315))
        x += 0.0118
    p.slot("Shelf", (0.197, 0, low + board), (0.115, 0.34, 0.32))
    _player(p, high)
    _lead(p, [(-0.17, 0.155, high + 0.03), (-0.17, y1 + 0.008, high + 0.02), (-0.172, y1 + 0.008, 0.03), (-0.14, y1 + 0.004, 0.006), (-0.06, y1 - 0.012, 0.006)])
    return p


# ---- rolling cart -------------------------------------------------------------------------------------------------------------------

@piece("Cart")
def cart():
    """Three deep trays on four posts and casters, the top tray's ends bent up into handles."""
    p = Prop("GO_Cart_01")
    steel = "tile_green"
    w, d, lip, sheet = 0.42, 0.33, 0.075, 0.006
    for name, z in (("TrayLow", 0.13), ("TrayMiddle", 0.39), ("TrayTop", 0.65)):
        outer, inner = lib.chamfered(0, 0, w / 2, d / 2, 0.02), lib.chamfered(0, 0, w / 2 - sheet, d / 2 - sheet, 0.017)
        lib.frame(p, steel, outer, inner, z, z + lip, bevel=0.0015)
        lib.prism(p, steel, lib.chamfered(0, 0, w / 2 - 0.002, d / 2 - 0.002, 0.019), z + 0.002, z + sheet)
        p.slot(name, (0, 0, z + sheet), (w - 0.04, d - 0.04, 0.17 if z < 0.6 else 0.3))
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * (w / 2 + 0.006), sy * (d / 2 - 0.045)
            lib.sweep(p, steel, [(x, y, 0.084), (x, y, 0.735)], 0.0135, n=4)
            cube.caster(p, (x, y, 0.085), (0, sy), RUBBER, STEEL, radius=0.03)
        x = sx * (w / 2 + 0.006)
        bow = [(x, -d / 2 + 0.045, 0.73), (x + sx * 0.012, -d / 2 + 0.055, 0.765), (x + sx * 0.012, d / 2 - 0.055, 0.765), (x, d / 2 - 0.045, 0.73)]
        lib.sweep(p, steel, bow, 0.0105, n=6)
    return p


# ---- ladder shelf -------------------------------------------------------------------------------------------------------------------

@piece("ShelfLadder")
def shelf_ladder():
    """Two rails leaning on the wall, four level shelves that get deeper towards the floor."""
    p = Prop("GH_Shelf_Ladder_01")
    w, high, wall = 0.60, 1.60, 0.20                                                       # the wall is at y = wall
    thick = 0.042
    foot, head = wall - 0.40, wall - 0.032

    def front(z):
        """How far forward the rail is at height z."""
        return foot + (head - foot) * z / high

    for s in (-1, 1):
        x = s * (w / 2 - 0.0125)
        rail = [(foot, 0.0), (foot + 0.048, 0.0), (wall, high - 0.03), (wall, high), (head, high)]
        p.loft_rings(IRON, [[Vector((u, y, z)) for y, z in rail] for u in (x - 0.0125, x + 0.0125)])
    for name, z in (("ShelfLowest", 0.22), ("ShelfLow", 0.60), ("ShelfMiddle", 0.97), ("ShelfHigh", 1.32)):
        near = front(z) + 0.004
        _box(p, OAK, (-w / 2 + 0.024, w / 2 - 0.024), (near, wall - 0.004), (z, z + 0.022))
        _box(p, OAK, (-w / 2 + 0.024, w / 2 - 0.024), (wall - 0.016, wall - 0.002), (z + 0.021, z + thick + 0.02))
        for s in (-1, 1):                                                                  # an arm of the rail under each end of it
            x = s * (w / 2 - 0.0125)
            _box(p, IRON, (x - 0.011, x + 0.011), (near + 0.012, wall - 0.002), (z - 0.012, z + 0.024))
        p.slot(name, (0, (near + wall) / 2 - 0.008, z + 0.022), (w - 0.08, wall - near - 0.03, 0.3))
    return p


# ---- honeycomb shelves --------------------------------------------------------------------------------------------------------------

@piece("ShelfHex")
def shelf_hex():
    """Three six-sided boxes that share their sides, open to the front, each a place for something small."""
    p = Prop("GH_Shelf_Hex_01")
    side, deep, thick = 0.145, 0.115, 0.014
    rise = side * sqrt(3) / 2                                                            # from the middle of one to its flat floor
    for name, x, z in (("Left", -1.5, -0.5), ("Middle", 0.0, 0.5), ("Right", 1.5, -0.5)):
        x, z = x * (side - 0.0006), z * (rise - 0.0005)
        outer, inner, back = ([(x + r * cos(pi * k / 3), z + r * sin(pi * k / 3)) for k in range(6)] for r in (side, side - thick * 2 / sqrt(3), side - 0.008))
        lib.frame(p, OAK, outer, inner, -deep, 0.0, plane="y")
        lib.prism(p, WALNUT, back, -0.006, -0.0008, plane="y")
        p.slot(name, (x, -deep / 2 - 0.002, z - rise + thick), (side - 0.025, 0.1, 2 * rise - 2 * thick - 0.02))
    return p


# ---- heater -------------------------------------------------------------------------------------------------------------------------

@piece("Heater")
def heater():
    """An oil-filled radiator: seven ribbed fins on two pipes, a control box with a dial and a lamp, wheels under both ends."""
    p = Prop("GH_SpaceHeater_01")
    fin, trim = "enamel_cream", IRON
    count, pitch, low, high = 7, 0.046, 0.085, 0.58
    first = -0.165
    half = 0.07
    for k in range(count):
        x = first + pitch * k
        rings = []
        for off, inset in ((-0.014, 0.012), (-0.006, 0.0), (0.006, 0.0), (0.014, 0.012)):
            pts = lib.chamfered(0, (low + high) / 2, half - inset, (high - low) / 2 - inset, 0.03)
            rings.append([Vector((x + off, y, z)) for y, z in pts])
        lib.skin(p, fin, rings)
    last = first + pitch * (count - 1)
    for z in (low + 0.05, high - 0.05):
        lib.sweep(p, fin, [(first, 0, z), (last + 0.03, 0, z)], 0.02, n=6)
    box = last + 0.028
    lib.block(p, trim, (box, -0.072, low + 0.012), (box + 0.07, 0.072, high - 0.01), cut=0.014)
    face = cube.Picture(p, 0.06, 0.4, -0.072, centre=(box + 0.035, 0.38))
    face.disc("office_dark", 0, 0.10, 0.02, 10)
    lib.lathe(p, "paint_white", [(-0.071, 0.013), (-0.088, 0.011)], centre=(box + 0.035, 0.48), axis="y", n=8)
    with p.part("Lamp", pivot=(box + 0.035, -0.072, 0.42), kind="lamp", limit=0):
        _box(p, "glow_red", (box + 0.026, box + 0.044), (-0.076, -0.07), (0.413, 0.427))
    p.emit("light", "Lamp", pos=(box + 0.035, -0.08, 0.42), colour="red", range=0.3, intensity=0.02, flicker=False, when="on", shape="point", part="Lamp", shine=1.0)
    p.trait("power", "blackout")
    for x in (first + 0.023, last - 0.023):                                                # a cross bar between two fins, a wheel at each end
        lib.sweep(p, trim, [(x, -0.11, 0.045), (x, 0.11, 0.045)], 0.012, n=4)
        _box(p, trim, (x - 0.008, x + 0.008), (-0.02, 0.02), (0.045, low + 0.06))
        for s in (-1, 1):
            p.cyl(RUBBER, (x, s * 0.112, 0.03), 0.03, 0.022, n=10, axis="x")
            lib.pin(p, trim, (x, s * 0.112), 0.007, 0.03, 0.052, n=6)
    lib.sweep(p, trim, [(first - 0.01, 0, high - 0.02), (first - 0.012, 0, high + 0.035), (first + 0.09, 0, high + 0.035), (first + 0.092, 0, high - 0.02)], 0.009, n=5)
    lib.sweep(p, BLACK, [(box + 0.06, 0.02, low + 0.06), (box + 0.085, 0.05, 0.05), (box + 0.05, 0.12, 0.006), (box - 0.05, 0.17, 0.005), (0.0, 0.18, 0.005)], 0.005, n=4)
    lib.block(p, BLACK, (-0.045, 0.166, 0.0), (0.004, 0.194, 0.02), cut=0.004)
    for v in (0.173, 0.187):
        _box(p, STEEL, (-0.066, -0.04), (v - 0.003, v + 0.003), (0.008, 0.012))
    return p


if __name__ == "__main__":
    common.palette_image()
    lib.run(PIECES, "Furniture")
