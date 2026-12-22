"""Garden furniture for the farm: raised beds, tilled soil, trellises with climbers, a bird bath and bird house, an arch, a cold frame
whose glass lid opens, and a garden gnome.

Run:  blender --python art/scripts/farm_yard.py
Sizes and parts are in docs/assets/briefs/farm-extras.md. One mesh each; only the cold frame has a moving part, its lid.
"""

import sys
from math import cos, pi, sin
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parent))
import farm_garden_kit as kit
import fresh_lib as lib
import nature_lib as nat
from farm_corn import UP, bearing
from fresh_lib import Prop
from mathutils import Vector

WOOD, POST, OLD = "wood_light", "wood_dark", "wood_grey"
WHITE, STONE, WATER = "paint_white", "concrete", "water_blue"
LEAF, SHADE, STEM, SKIN = "corn_green", "leaf_dark", "bark", "skin"
CLEMATIS, ROSE, HEART = "grape_purple", "fabric_pink", "paint_yellow"
SMOCK, BOOT = "golden", "dark_brown"
BED_SOIL = 0.33

PIECES, piece = lib.registry()


def bed_frame(p):
    """A 2 x 1 m bed of two courses of boards on four corner posts, filled with soil."""
    for x in (-0.95, 0.95):
        for y in (-0.45, 0.45):
            p.box(POST, (x, y, 0.21), (0.1, 0.1, 0.42))
    for z in (0.095, 0.295):
        for side in (-1.0, 1.0):
            p.box(WOOD, (0.0, side * 0.47, z), (1.98, 0.05, 0.19))
            p.box(WOOD, (side * 0.97, 0.0, z), (0.05, 0.9, 0.19))
    lib.block(p, kit.SOIL, (-0.95, -0.45, 0.02), (0.95, 0.45, BED_SOIL))


@piece("RaisedBed_01")
def raised_bed():
    p = Prop("GT_RaisedBed_01")
    bed_frame(p)
    return p


def rosette(p, at, leaves, shape, colour, turn):
    """Leaves round a root; `shape` is their (reach, rise, width)."""
    reach, rise, width = shape
    for k in range(leaves):
        end = at + bearing(turn + 2 * pi * k / leaves) * reach + UP * rise
        kit.tip(p, at, end, width, colour, cup=0.3)


@piece("RaisedBedPlanted_01")
def planted_bed():
    p = Prop("GT_RaisedBedPlanted_01")
    bed_frame(p)
    rng = Random(6401)
    for x in kit.spots(5, 1.8):
        rosette(p, Vector((x, -0.2, BED_SOIL - 0.02)), 6, (0.15, 0.1, 0.14), LEAF, rng.uniform(0, 2))
        for dx in (-0.07, 0.07):
            rosette(p, Vector((x + dx, 0.22, BED_SOIL - 0.02)), 4, (0.07, 0.2, 0.06), SHADE, rng.uniform(0, 2))
    return p


@piece("SoilStrip_01")
def soil_strip():
    p = Prop("GT_SoilStrip_01")
    lib.block(p, kit.SOIL, (-1.0, -0.4, 0.0), (1.0, 0.4, 0.025))
    for y in (-0.26, 0.0, 0.26):
        lib.prism(p, kit.SOIL, [(y - 0.1, 0.015), (y + 0.1, 0.015), (y + 0.035, 0.09), (y - 0.035, 0.09)], -1.0, 1.0, plane="x")
    return p


def lattice(p):
    """A 1.2 m wide, 1.9 m high trellis: two posts, uprights and rails."""
    for x in (-0.57, 0.57):
        p.box(POST, (x, 0.0, 0.95), (0.06, 0.06, 1.9))
    for x in (-0.3, 0.0, 0.3):
        p.box(WOOD, (x, 0.0, 1.05), (0.035, 0.025, 1.6))
    for z in (0.35, 0.75, 1.15, 1.55, 1.82):
        p.box(WOOD, (0.0, -0.022, z), (1.14, 0.022, 0.035))


def star_flower(p, at, radius, rng):
    """A wide flat six-petalled flower facing the front, with a yellow middle."""
    turn = rng.uniform(0, pi)
    shell = nat.Shell()
    ring = []
    for k in range(12):
        angle = turn + pi * k / 6
        r = radius if k % 2 else radius * 0.45
        ring.append(shell.vert(at + Vector((cos(angle) * r, 0.0, sin(angle) * r))))
    front, back = shell.vert(at + Vector((0, -0.022, 0))), shell.vert(at + Vector((0, 0.022, 0)))
    for k in range(12):
        m = (k + 1) % 12
        shell.face((ring[k], ring[m], front), CLEMATIS)
        shell.face((ring[m], ring[k], back), CLEMATIS)
    shell.commit(p)
    lib.lathe(p, HEART, [(at.y - 0.035, radius * 0.14), (at.y - 0.015, radius * 0.22)], centre=(at.x, at.z), axis="y", n=6)


def rose_flower(p, at, radius, rng):
    kit.globe(p, at, radius, ROSE, rng)
    kit.globe(p, at + Vector((0.0, -radius * 0.7, radius * 0.2)), radius * 0.5, ROSE, rng)


def climbing_stems(p, rng):
    """Two stems winding up the front of a lattice; returns the places along them where leaves grow."""
    nodes = []
    for side in (-1.0, 1.0):
        line = [Vector((side * 0.25, -0.045, 0.0))]
        for k in range(1, 9):
            x = side * (0.27 + 0.13 * sin(k * 1.3 + side * 2.0) + rng.uniform(-0.04, 0.04)) if k < 8 else side * 0.08
            line.append(Vector((x, -0.045, k * 0.228 + (rng.uniform(-0.05, 0.05) if k < 8 else 0.0))))
        for a, b in zip(line, line[1:]):
            kit.bar(p, a, b, 0.016, STEM, thin=0.9)
            nodes += [a.lerp(b, t) for t in (0.35, 0.8)]
    return nodes


def climber(p, rng, flower, count, size):
    """Stems winding up the front of a lattice from two roots, with leaves off them and flowers on them."""
    nodes = climbing_stems(p, rng)
    for n, at in enumerate(nodes):
        for k in range(3):
            angle = rng.uniform(-0.3, pi + 0.3) + (pi if rng.random() < 0.15 else 0.0)
            reach = rng.uniform(0.13, 0.22)
            end = at + Vector((cos(angle) * reach, -rng.uniform(0.02, 0.09), sin(angle) * reach * 0.8 - 0.02))
            end.z = max(0.03, end.z)
            kit.tip(p, at, end, reach * 0.7, LEAF if (n + k) % 3 else SHADE, cup=0.2, roll=pi / 2 + rng.uniform(-0.5, 0.5))
    upper = [at for at in nodes if at.z > 0.55]
    rng.shuffle(upper)
    for at in upper[:count]:
        flower(p, at + Vector((0.0, -0.045, 0.0)), rng.uniform(*size), rng)


@piece("TrellisClematis_01")
def trellis_clematis():
    p = Prop("GT_TrellisClematis_01")
    lattice(p)
    climber(p, Random(6501), star_flower, 13, (0.075, 0.095))
    return p


@piece("TrellisRose_01")
def trellis_rose():
    p = Prop("GT_TrellisRose_01")
    lattice(p)
    climber(p, Random(6601), rose_flower, 18, (0.048, 0.06))
    return p


@piece("BirdBath_01")
def bird_bath():
    p = Prop("GT_BirdBath_01")
    lib.lathe(p, STONE, [(0.0, 0.2), (0.07, 0.2), (0.12, 0.09), (0.55, 0.07), (0.62, 0.13)], n=10)
    lib.lathe(p, STONE, [(0.6, 0.12), (0.68, 0.3), (0.75, 0.32), (0.75, 0.27), (0.69, 0.2), (0.68, 0.05)], n=12)
    lib.lathe(p, WATER, [(0.675, 0.19), (0.72, 0.235)], n=12)
    return p


@piece("BirdHouse_01")
def bird_house():
    p = Prop("GT_BirdHouse_01")
    lib.block(p, POST, (-0.045, -0.045, 0.0), (0.045, 0.045, 1.42))
    lib.block(p, POST, (-0.1, -0.1, 1.38), (0.1, 0.1, 1.43))
    lib.prism(p, "tile_blue", [(-0.14, 1.42), (0.14, 1.42), (0.14, 1.68), (0.0, 1.79), (-0.14, 1.68)], -0.12, 0.12, plane="y")
    # both slopes as one solid: two that met at the ridge would share a face, and lose it
    lib.prism(p, "barn_red", [(-0.2, 1.62), (0.0, 1.775), (0.2, 1.62), (0.2, 1.665), (0.0, 1.825), (-0.2, 1.665)], -0.17, 0.15,
              plane="y")
    lib.lathe(p, "black", [(-0.128, 0.042), (-0.115, 0.042)], centre=(0.0, 1.62), axis="y", n=8)
    lib.rod(p, WOOD, (0.0, -0.115, 1.525), (0.0, -0.19, 1.525), 0.012)
    return p


@piece("GardenArch_01")
def garden_arch():
    p = Prop("GT_GardenArch_01")
    arc = [(0.7 * cos(a), 1.7 + 0.55 * sin(a)) for a in (pi - pi * k / 8 for k in range(9))]
    for y in (-0.22, 0.22):
        path = [(-0.7, y, 0.0), *((x, y, z) for x, z in arc), (0.7, y, 0.0)]
        lib.sweep(p, WHITE, path, 0.028, n=4)
    for x, z in (*((s * 0.7, z) for s in (-1.0, 1.0) for z in (0.3, 0.7, 1.1, 1.5)), *arc[1:-1]):
        lib.rod(p, WHITE, (x, -0.22, z), (x, 0.22, z), 0.018, n=4)
    for side in (-0.7, 0.7):
        lib.rod(p, WHITE, (side, -0.22, 0.3), (side, 0.22, 1.1), 0.014, n=4)
        lib.rod(p, WHITE, (side, 0.22, 0.7), (side, -0.22, 1.5), 0.014, n=4)
    return p


def slope(y):
    """The height of the cold frame's rim at depth y: lower in front."""
    return 0.28 + (y + 0.4) / 0.8 * 0.18


def along(p, colour, ys, xs, lift, thick):
    """A sloping bar or pane lying on the cold frame's rim, from ys[0] to ys[1] and xs[0] to xs[1]."""
    y0, y1 = ys
    outline = [(y0, slope(y0) + lift), (y1, slope(y1) + lift), (y1, slope(y1) + lift + thick), (y0, slope(y0) + lift + thick)]
    lib.prism(p, colour, outline, *xs, plane="x")


@piece("ColdFrame_01")
def cold_frame():
    p = Prop("GT_ColdFrame_01")
    for xs in ((-0.6, -0.55), (0.55, 0.6)):
        lib.prism(p, OLD, [(-0.4, 0.0), (0.4, 0.0), (0.4, slope(0.4)), (-0.4, slope(-0.4))], *xs, plane="x")
    lib.block(p, OLD, (-0.56, -0.4, 0.0), (0.56, -0.35, slope(-0.4)))
    lib.block(p, OLD, (-0.56, 0.35, 0.0), (0.56, 0.4, slope(0.35)))
    lib.block(p, kit.SOIL, (-0.56, -0.36, 0.0), (0.56, 0.36, 0.1))
    rng = Random(6701)
    for x in kit.spots(5, 1.0):
        for y in (-0.17, 0.15):
            rosette(p, Vector((x, y, 0.08)), 4, (0.07, 0.08, 0.07), LEAF, rng.uniform(0, 2))
    with p.part("Lid", pivot=(0.0, 0.4, slope(0.4) + 0.005), kind="hinge", axis="x", limit=-70):
        for xs in ((-0.62, -0.55), (0.55, 0.62), (-0.025, 0.025)):
            along(p, WHITE, (-0.43, 0.41), xs, 0.004, 0.04)
        for ys in ((-0.43, -0.37), (0.35, 0.41)):
            along(p, WHITE, ys, (-0.56, 0.56), 0.005, 0.038)
        for xs in ((-0.56, -0.02), (0.02, 0.56)):
            along(p, "clear_glass", (-0.38, 0.36), xs, 0.018, 0.008)
    return p


def gnome_body(p):
    """Base, boots, legs, smock, belt, head, beard and face."""
    lib.lathe(p, STONE, [(0.0, 0.16), (0.035, 0.15)], n=10)
    for x in (-0.06, 0.06):
        lib.tube(p, BOOT, "y", [(-0.11, 0.045, 0.025, x, 0.058), (0.02, 0.05, 0.04, x, 0.07)], n=8)
        lib.lathe(p, "navy", [(0.07, 0.042), (0.17, 0.05)], centre=(x, 0.0), n=8)
    lib.lathe(p, SMOCK, [(0.14, 0.12), (0.2, 0.125), (0.34, 0.085), (0.37, 0.05)], n=10)
    lib.lathe(p, BOOT, [(0.205, 0.128), (0.235, 0.12)], n=10)
    lib.lathe(p, SKIN, [(0.35, 0.055), (0.39, 0.075), (0.45, 0.07), (0.48, 0.04)], n=10)
    lib.prism(p, WHITE, [(-0.075, 0.41), (-0.045, 0.3), (0.0, 0.25), (0.045, 0.3), (0.075, 0.41), (0.0, 0.39)], -0.115, -0.04,
              bevel=0.012, plane="y")
    kit.globe(p, (0.0, -0.085, 0.415), 0.025, "pink", Random(1))
    for x in (-0.028, 0.028):
        p.box("black", (x, -0.069, 0.445), (0.012, 0.012, 0.016))


@piece("Gnome_01")
def gnome():
    """An original gnome in a mustard smock and a teal hat with a flopped tip, holding a carrot as long as their arm."""
    p = Prop("GT_Gnome_01")
    gnome_body(p)
    lib.sweep(p, "tile_green", [(0.0, 0.0, 0.46), (0.0, 0.0, 0.53), (0.015, 0.0, 0.62), (0.07, 0.0, 0.66), (0.13, 0.0, 0.63)],
              [0.095, 0.064, 0.038, 0.022, 0.006], n=8)
    for side in (-1.0, 1.0):
        hand = (side * 0.07, -0.13, 0.25)
        lib.sweep(p, SMOCK, [(side * 0.075, 0.0, 0.33), (side * 0.13, -0.04, 0.27), hand], [0.035, 0.03, 0.024], n=6)
        kit.globe(p, hand, 0.028, SKIN, Random(2))
    lib.sweep(p, "food_orange", [(-0.11, -0.14, 0.25), (-0.02, -0.14, 0.255), (0.1, -0.14, 0.26)], [0.006, 0.022, 0.036], n=6)
    for k in range(3):
        kit.tip(p, (0.095, -0.14, 0.26), (0.17, -0.14 + (k - 1) * 0.035, 0.3 + 0.015 * k), 0.035, LEAF)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Farm")
