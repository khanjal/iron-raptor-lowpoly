"""Empty storage for a shed and yard: pegboard, tool rail, metal and plank shelving, milk can stand, feed bin and saddle rack.

Run:  blender --python art/scripts/farm_storage.py
Sizes and parts are in docs/assets/briefs/farm-extras.md. Front is -Y. Wall pieces have their origin at the mount's middle with
their backs on y = 0; the rest stand on z = 0. Each slot (Prop.slot) says where things go and how much room they have: its z size
is the clear height above a shelf, or below a hook.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import nature_lib as nat
from fresh_lib import Prop

WOOD, OLD, DARK_WOOD, ZINC, IRON, HOLE = "wood_light", "wood_grey", "wood_dark", "metal_galv", "metal_dark", "black"
LEATHER = "leather_brown"
BOARD = "tan"
HOOK = "Hook"

PIECES, piece = lib.registry()


def span(p, colour, x0, x1, y0, y1, z0, z1):
    lib.block(p, colour, (x0, y0, z0), (x1, y1, z1))


# ---- pegboard --------------------------------------------------------------------------------------------------------------------

WIDE, TALL = 1.2, 0.9
FACE, BACK = -0.040, -0.020        # the board's two sides; battens hold it off the wall
COLUMNS, ROWS, PITCH, HALF = 10, 7, 0.11, 0.009


def cuts(length, count):
    """The grid lines of a board: its two edges and both sides of every hole."""
    out = [-length / 2]
    for k in range(count):
        middle = (k - (count - 1) / 2) * PITCH
        out += [middle - HALF, middle + HALF]
    return out + [length / 2]


def holed_board(p):
    """A closed board whose front face is a grid, the small squares of it dark: the holes are colour in the surface."""
    xs, zs = cuts(WIDE, COLUMNS), cuts(TALL, ROWS)
    shell = nat.Shell()
    front = [[shell.vert((x, FACE, z)) for x in xs] for z in zs]
    for j in range(len(zs) - 1):
        for i in range(len(xs) - 1):
            colour = HOLE if i % 2 and j % 2 else BOARD
            shell.face((front[j][i], front[j][i + 1], front[j + 1][i + 1], front[j + 1][i]), colour)
    rim = front[0] + [row[-1] for row in front[1:]] + front[-1][-2::-1] + [row[0] for row in front[-2:0:-1]]
    behind = [shell.vert((shell.verts[i].x, BACK, shell.verts[i].z)) for i in rim]
    for k, here in enumerate(rim):
        after = (k + 1) % len(rim)
        shell.face((here, rim[after], behind[after], behind[k]), BOARD)
    shell.face(behind, BOARD)
    shell.commit(p)


@piece("Pegboard_01")
def pegboard():
    p = Prop("GC_Pegboard_01")
    holed_board(p)
    for x in (-0.5, 0.5):
        span(p, WOOD, x - 0.03, x + 0.03, BACK - 0.002, 0.0, -TALL / 2 + 0.02, TALL / 2 - 0.02)
    spots = ((-0.44, 0.22), (-0.22, 0.22), (0.0, 0.22), (0.22, 0.22), (0.44, 0.22), (-0.33, -0.11), (0.11, -0.11), (0.33, -0.11))
    for n, (x, z) in enumerate(spots, 1):
        lib.sweep(p, ZINC, [(x, FACE + 0.008, z), (x, -0.135, z), (x, -0.155, z + 0.055)], 0.011, n=4)
        p.slot(f"{HOOK}{n}", (x, -0.11, z), (0.18, 0.12, 0.3 if z > 0 else 0.32))
    return p


# ---- tool rail -------------------------------------------------------------------------------------------------------------------

@piece("ToolRack_01")
def tool_rail():
    """A wall board with five pairs of prongs; a long handle drops between a pair and hangs by its head."""
    p = Prop("GC_ToolRack_01")
    span(p, DARK_WOOD, -0.6, 0.6, -0.032, 0.0, -0.06, 0.06)
    for n in range(5):
        x = -0.46 + 0.23 * n
        for side in (-1, 1):
            at = x + side * 0.028
            lib.sweep(p, ZINC, [(at, -0.02, 0.0), (at, -0.12, 0.0), (at, -0.14, 0.05)], 0.011, n=4)
        lib.pin(p, ZINC, (x - 0.115, -0.034), 0.007, -0.006, 0.006, n=6)
        p.slot(f"Tool{n + 1}", (x, -0.08, 0.012), (0.2, 0.1, 1.25))
    lib.pin(p, ZINC, (0.575, -0.034), 0.007, -0.006, 0.006, n=6)
    return p


# ---- metal shop shelf ------------------------------------------------------------------------------------------------------------

SHELF_Z = (0.12, 0.6, 1.1, 1.6)
POST_TOP = 1.8


@piece("ShopShelf_01")
def shop_shelf():
    p = Prop("GC_ShopShelf_01")
    for x in (-0.5, 0.5):
        for y in (-0.225, 0.225):
            span(p, IRON, x - 0.018, x + 0.018, y - 0.018, y + 0.018, 0.0, POST_TOP)
    for n, z in enumerate(SHELF_Z, 1):
        span(p, ZINC, -0.497, 0.497, -0.222, 0.222, z - 0.012, z)
        for y0, y1 in ((-0.234, -0.216), (0.216, 0.234)):
            span(p, ZINC, -0.484, 0.484, y0, y1, z - 0.04, z - 0.006)
        clear = (SHELF_Z[n] - 0.04 - z) if n < len(SHELF_Z) else 0.4
        p.slot(f"Shelf{n}", (0.0, 0.0, z), (0.94, 0.4, clear))
    for a, b in (((-0.49, 0.2), (0.49, 1.6)), ((0.49, 0.2), (-0.49, 1.6))):
        lib.sweep(p, IRON, [(a[0], 0.236, a[1]), (b[0], 0.236 + (0.006 if a[0] > 0 else 0.0), b[1])], 0.007, n=4)
    return p


# ---- plank shelf -----------------------------------------------------------------------------------------------------------------

PLANKS_Z = (0.14, 0.6, 1.08)


@piece("WoodShelf_01")
def wood_shelf():
    """Rough boards: two plank sides, three shelves of two boards each and a brace across the back."""
    p = Prop("GC_WoodShelf_01")
    for x in (-0.55, 0.55):
        span(p, OLD, x - 0.02, x + 0.02, -0.2, -0.008, 0.0, 1.5)
        span(p, WOOD, x - 0.018, x + 0.018, 0.0, 0.2, 0.0, 1.47)
        span(p, DARK_WOOD, x - 0.016, x + 0.016, -0.012, 0.006, 0.3, 1.3)
    for n, z in enumerate(PLANKS_Z, 1):
        span(p, WOOD if n % 2 else OLD, -0.585, 0.578, -0.205, -0.004, z - 0.035, z)
        span(p, OLD if n % 2 else WOOD, -0.572, 0.59, 0.004, 0.196, z - 0.033, z - 0.002)
        clear = (PLANKS_Z[n] - 0.035 - z) if n < len(PLANKS_Z) else 0.42
        p.slot(f"Shelf{n}", (0.0, 0.0, z), (1.05, 0.38, clear))
    lib.sweep(p, DARK_WOOD, [(-0.54, 0.208, 0.2), (0.54, 0.208, 1.38)], 0.018, n=4)
    return p


# ---- milk can stand --------------------------------------------------------------------------------------------------------------

STAND_Z = 0.4


@piece("MilkCanStand_01")
def milk_stand():
    """The low plank platform by the gate that full cans wait on."""
    p = Prop("GC_MilkCanStand_01")
    for x in (-0.55, 0.55):
        for y in (-0.19, 0.19):
            span(p, DARK_WOOD, x - 0.04, x + 0.04, y - 0.04, y + 0.04, 0.0, STAND_Z - 0.09)
        span(p, DARK_WOOD, x - 0.045, x + 0.045, -0.251, 0.251, STAND_Z - 0.092, STAND_Z - 0.033)
    for k in range(4):
        y = -0.255 + 0.129 * k
        span(p, WOOD if k % 2 else OLD, -0.66 + 0.008 * k, 0.65 + 0.006 * (k % 3), y, y + 0.122, STAND_Z - 0.035, STAND_Z)
    lib.sweep(p, OLD, [(-0.53, -0.235, 0.05), (0.53, -0.235, STAND_Z - 0.12)], 0.016, n=4)
    for n, x in enumerate((-0.42, 0.0, 0.42), 1):
        p.slot(f"Can{n}", (x, 0.0, STAND_Z), (0.41, 0.41, 0.8))
    return p


# ---- feed bin --------------------------------------------------------------------------------------------------------------------

BIN_X, BIN_Y = 0.62, 0.32           # half the outside
BOARD_T = 0.03
FRONT_TOP, BACK_TOP = 0.80, 0.98


def rise_at(y):
    """The height of the bin's sloping rim at depth y."""
    return FRONT_TOP + (BACK_TOP - FRONT_TOP) * (y + BIN_Y) / (2 * BIN_Y)


def feed_lid(p):
    pivot = (0.0, BIN_Y + 0.012, BACK_TOP + 0.014)
    with p.part("Lid", pivot=pivot, kind="hinge", axis="x", limit=-100.0):
        front, back = -BIN_Y - 0.03, BIN_Y
        lib.prism(p, OLD, [(front, rise_at(front) + 0.002), (back, rise_at(back) + 0.002), (back, rise_at(back) + 0.028),
                           (front, rise_at(front) + 0.028)], -BIN_X - 0.015, BIN_X + 0.015, plane="x")
        for x in (-0.4, 0.4):
            lib.sweep(p, IRON, [(x, back - 0.2, rise_at(back - 0.2) + 0.031), (x, back - 0.004, BACK_TOP + 0.031),
                                (x, pivot[1], pivot[2])], 0.008, n=4)
        for x in (-0.4, 0.4):                                   # the knuckles the lid turns on
            lib.sweep(p, IRON, [(x - 0.03, pivot[1], pivot[2]), (x + 0.03, pivot[1], pivot[2])], 0.0045, n=6)
        span(p, IRON, -0.05, 0.05, front - 0.012, front + 0.004, rise_at(front) - 0.012, rise_at(front) + 0.018)


@piece("FeedBin_01")
def feed_bin():
    """A plank bin of two compartments under one sloping lid."""
    p = Prop("GC_FeedBin_01")
    span(p, DARK_WOOD, -BIN_X + 0.004, BIN_X - 0.004, -BIN_Y + 0.004, BIN_Y - 0.004, 0.05, 0.09)
    span(p, WOOD, -BIN_X, BIN_X, -BIN_Y, -BIN_Y + BOARD_T, 0.0, FRONT_TOP - 0.004)
    span(p, WOOD, -BIN_X, BIN_X, BIN_Y - BOARD_T, BIN_Y, 0.0, BACK_TOP - 0.01)
    inner = BIN_Y - BOARD_T + 0.003
    slope = [(-inner, 0.05), (inner, 0.05), (inner, rise_at(inner) - 0.004), (-inner, rise_at(-inner) - 0.004)]
    for x0, x1, colour in ((-BIN_X + 0.002, -BIN_X + BOARD_T, OLD), (BIN_X - BOARD_T, BIN_X - 0.002, OLD),
                           (-0.015, 0.015, WOOD)):
        lib.prism(p, colour, slope, x0, x1, plane="x")
    for x in (-0.52, 0.0, 0.52):
        span(p, DARK_WOOD, x - 0.03, x + 0.03, -BIN_Y - 0.012, -BIN_Y + 0.004, 0.02, FRONT_TOP - 0.03)
    for x, name in ((-0.303, "BinLeft"), (0.303, "BinRight")):
        p.slot(name, (x, 0.0, 0.09), (0.56, 0.55, 0.68))
    for x in (-0.4, 0.4):                                       # the hinges' fixed leaves, up to the lid's turning line
        span(p, IRON, x - 0.035, x + 0.035, BIN_Y - 0.004, BIN_Y + 0.018, BACK_TOP - 0.08, BACK_TOP - 0.01)
        span(p, IRON, x - 0.031, x + 0.031, BIN_Y + 0.006, BIN_Y + 0.016, BACK_TOP - 0.014, BACK_TOP + 0.018)
    feed_lid(p)
    return p


# ---- saddle rack -----------------------------------------------------------------------------------------------------------------

@piece("SaddleRack_01")
def saddle_rack():
    """A stand with a rounded saddle tree on two splayed leg frames, and a shelf between them for brushes."""
    p = Prop("GC_SaddleRack_01")
    tree = [(-0.17, 0.90), (-0.12, 0.99), (-0.05, 1.03), (0.05, 1.03), (0.12, 0.99), (0.17, 0.90), (0.12, 0.88), (0.0, 0.95),
            (-0.12, 0.88)]
    lib.prism(p, LEATHER, tree, -0.32, 0.32, plane="y")
    for y in (-0.25, 0.25):
        for side in (-1, 1):
            lib.sweep(p, DARK_WOOD, [(side * 0.27, y, 0.0048), (side * 0.02, y, 0.95)], 0.026, n=4)
        span(p, DARK_WOOD, -0.19, 0.19, y - 0.018, y + 0.018, 0.29, 0.34)
    for k in (-1, 0, 1):
        span(p, WOOD, k * 0.11 - 0.05, k * 0.11 + 0.05, -0.29, 0.29, 0.338, 0.362)
    span(p, DARK_WOOD, -0.03, 0.03, -0.27, 0.27, 0.925, 0.965)
    p.slot("Saddle", (0.0, 0.0, 1.03), (0.5, 0.65, 0.45))
    p.slot("Under", (0.0, 0.0, 0.362), (0.3, 0.5, 0.3))
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Storage")
