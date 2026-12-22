"""A street mail collection box with its hopper and collection door, and a bus stop shelter
(docs/assets/briefs/containers-street.md).

Run through tools/build_site_assets.py, group "street_shelter".
"""

from math import cos, radians, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_inlay as inlay
import fresh_lib as lib
from fresh_lib import Prop, block, frame, lathe, prism
from mathutils import Vector

BODY, GALV, IRON, BLACK = "truck_blue", "metal_galv", "metal_dark", "black"
PANE, WOOD = "clear_glass", "wood_light"
WHITE, RED, YELLOW, BLUE, GREEN = "label_white", "label_red", "paint_yellow", "label_blue", "tractor_green"
HINGE = "hinge"
WALL = 0.006
HOPPER = (0.78, 0.97)         # the hopper's opening: foot and top
DOOR = (0.2, 0.70)
OPENING = 0.18                # half the width of both openings

PIECES, piece = lib.registry()


def _arc(ry, rz, steps=8):
    """The rounded top, front to back seen from the side: (y, z) from the back edge over to the front one."""
    return [(ry * cos(radians(180 * k / steps)), 1.0 + rz * sin(radians(180 * k / steps))) for k in range(steps + 1)]


def _box_shell(p):
    """The hollow box: front wall with the two openings, two sides, the back and rounded top as one folded sheet, the floor."""
    holes = [inlay.rect(-OPENING, HOPPER[0], OPENING, HOPPER[1]), inlay.rect(-OPENING, DOOR[0], OPENING, DOOR[1])]
    inlay.slab(p, BODY, inlay.rect(-0.25, 0.12, 0.25, 1.0), inlay.plane((0, -0.25, 0), (1, 0, 0), (0, 0, 1)), WALL, holes=holes)
    inner = 0.25 - WALL
    for side in (-1, 1):
        outline = [(-inner, 0.12), (0.25, 0.12)] + _arc(0.25, 0.27) + [(-inner, 1.0)]
        prism(p, BODY, outline, min(side * inner, side * 0.25), max(side * inner, side * 0.25), plane="x")
    outer = [(0.25, 0.12)] + _arc(0.25, 0.27)
    under = [(inner, 0.12)] + _arc(inner, 0.27 - WALL)
    inlay.ribbon(p, BODY, outer, under, -inner, inner, lambda y, z, x: Vector((x, y, z)))
    block(p, BODY, (-inner, -inner, 0.12), (inner, inner, 0.126))


def _knuckle(p, colour, axis, a, b, centre):
    lathe(p, colour, [(a, 0.008), (b, 0.008)], centre=centre, axis=axis, n=8)


def _hopper(p):
    """The drop hopper, hinged along its foot: a front flush with the wall, a cheek at each side and a pull bar."""
    foot = HOPPER[0]
    with p.part("Hopper", pivot=(0, -0.25, foot), kind=HINGE, axis="x", limit=45):
        x = OPENING - 0.001
        block(p, BODY, (-x, -0.25, foot + 0.001), (x, -0.25 + WALL, HOPPER[1] - 0.001))
        cheek = [(-0.245, foot + 0.003)] + [(-0.245 + 0.18 * sin(radians(a)), foot + 0.003 + 0.18 * cos(radians(a)))
                                            for a in (0, 12, 24, 36, 48)]
        for side in (-1, 1):
            prism(p, BODY, cheek, min(side * (x - 0.005), side * x), max(side * (x - 0.005), side * x), plane="x")
        inlay.bar(p, GALV, [(-0.09, -0.247, 0.935), (-0.09, -0.272, 0.935), (0.09, -0.272, 0.935), (0.09, -0.247, 0.935)], 0.01, n=6)
        _knuckle(p, IRON, "x", -0.08, 0.08, (-0.25, foot))
    for a, b in ((-0.17, -0.08), (0.08, 0.17)):
        _knuckle(p, IRON, "x", a, b, (-0.25, foot))


def _collection_door(p):
    """The collector's door below, hinged on its left, with a lock."""
    hinge = -OPENING
    with p.part("CollectionDoor", pivot=(hinge, -0.25, 0.45), kind=HINGE, axis="z", limit=-110):
        block(p, BODY, (hinge + 0.001, -0.25, DOOR[0] + 0.001), (OPENING - 0.001, -0.25 + WALL, DOOR[1] - 0.001))
        lathe(p, GALV, [(-0.262, 0.018), (-0.249, 0.018)], centre=(0.13, 0.46), axis="y", n=10)
        lathe(p, BLACK, [(-0.264, 0.006), (-0.261, 0.006)], centre=(0.13, 0.46), axis="y", n=6)
        _knuckle(p, IRON, "z", 0.33, 0.57, (hinge, -0.25))
    for a, b in ((0.25, 0.33), (0.57, 0.65)):
        _knuckle(p, IRON, "z", a, b, (hinge, -0.25))


@piece("CollectionBox")
def collection_box():
    """A street mail box: hollow, on four short legs, with a tip-out hopper and a locked collection door."""
    p = Prop("GR_CollectionBox_01")
    for x in (-0.205, 0.205):
        for y in (-0.205, 0.205):
            block(p, BODY, (x - 0.025, y - 0.025, 0.008), (x + 0.025, y + 0.025, 0.122))
            block(p, IRON, (x - 0.042, y - 0.042, 0.0), (x + 0.042, y + 0.042, 0.01))
    _box_shell(p)
    _hopper(p)
    _collection_door(p)
    return p


def _roof_under(y):
    """The underside of the sloping roof tray."""
    return 2.44 - 0.08 * (y + 0.725) / 1.45


def _frame_and_roof(p):
    for x in (-1.42, 1.42):
        for y in (-0.62, 0.62):
            block(p, IRON, (x - 0.032, y - 0.032, 0.008), (x + 0.032, y + 0.032, _roof_under(y) + 0.008))
            block(p, IRON, (x - 0.07, y - 0.07, 0.0), (x + 0.07, y + 0.07, 0.012))
    prism(p, IRON, [(-0.725, 2.44), (0.70, _roof_under(0.70)), (0.70, _roof_under(0.70) + 0.055), (-0.725, 2.50)], -1.525, 1.525,
          plane="x")
    block(p, IRON, (-1.525, 0.695, 2.30), (1.525, 0.725, 2.42))


def _glazing(p):
    """Three panes in rails along the back and one at the left end."""
    for z in (0.25, 2.12):
        block(p, IRON, (-1.40, 0.60, z), (1.40, 0.64, z + 0.05))
        block(p, IRON, (-1.44, -0.60, z), (-1.40, 0.60, z + 0.05))
    for x in (-0.47, 0.47):
        block(p, IRON, (x - 0.022, 0.598, 0.29), (x + 0.022, 0.642, 2.13))
    for x0, x1 in ((-1.392, -0.487), (-0.453, 0.453), (0.487, 1.392)):
        block(p, PANE, (x0, 0.616, 0.295), (x1, 0.624, 2.125))
    block(p, PANE, (-1.424, -0.592, 0.295), (-1.416, 0.592, 2.125))


def _poster(p):
    """The poster case closing the right end, an abstract picture on both faces."""
    frame(p, IRON, inlay.rect(-0.595, 0.45, 0.595, 1.95), inlay.rect(-0.535, 0.51, 0.535, 1.89), 1.38, 1.46, plane="x")
    marks = [(YELLOW, inlay.regular(12, 0.25, -0.15, 1.45)), (RED, [(-0.45, 0.62), (0.2, 0.62), (-0.13, 1.25)]),
             (BLUE, inlay.rect(0.05, 0.75, 0.42, 1.2)), (GREEN, [(0.0, 1.55), (0.45, 1.75), (0.4, 1.85), (-0.05, 1.65)])]
    for side in (-1, 1):
        place = inlay.plane((1.42 + side * 0.022, 0, 0), (0, side, 0), (0, 0, 1))
        inlay.slab(p, WHITE, inlay.rect(-0.54, 0.505, 0.54, 1.895), place, 0.02, marks)


def _bench(p):
    """Three slats on brackets that reach the back posts and the two mullions."""
    for y in (0.29, 0.385, 0.48):
        block(p, WOOD, (-1.40, y, 0.428), (1.40, y + 0.075, 0.46), cut=0.005)
    for x in (-1.39, -0.47, 0.47, 1.39):
        block(p, IRON, (x - 0.02, 0.30, 0.39), (x + 0.02, 0.615, 0.43))
        inlay.bar(p, IRON, [(x, 0.36, 0.40), (x, 0.61, 0.27)], 0.016)


def _bus(p):
    """The blade sign under the roof's front edge: a plain bus on both faces."""
    for y in (-0.66, -0.40):
        block(p, IRON, (1.145, y - 0.008, 2.26), (1.155, y + 0.008, _roof_under(y) + 0.008))
    body = [(-0.13, 2.04), (0.13, 2.04), (0.13, 2.2), (0.11, 2.22), (-0.11, 2.22), (-0.13, 2.2)]
    marks = [(WHITE, body), (BLUE, inlay.rect(-0.11, 2.12, 0.11, 2.19)), (WHITE, inlay.rect(-0.003, 2.12, 0.003, 2.19))]
    for u in (-0.075, 0.075):
        marks.append((WHITE, inlay.regular(8, 0.028, u, 2.02)))
        marks.append((BLUE, inlay.regular(6, 0.01, u, 2.018)))
    marks = [(colour, poly) for colour, poly in marks if poly[0][1] > 1.96]
    for side in (-1, 1):
        place = (lambda s: lambda u, v: Vector((1.15 + s * 0.008, -0.53 + s * u, v)))(side)
        inlay.slab(p, BLUE, inlay.rect(-0.17, 1.95, 0.17, 2.27), place, 0.008, marks)


def _route_panel(p):
    """The route board on the back glazing: three coloured lines with their stops."""
    marks = []
    for colour, z, turn in ((RED, 1.55, 1.34), (BLUE, 1.40, 1.2), (GREEN, 1.25, 1.42)):
        marks.append((colour, [(0.63, z - 0.014), (0.86, z - 0.014), (0.95, turn - 0.014), (1.17, turn - 0.014),
                               (1.17, turn + 0.014), (0.95, turn + 0.014), (0.86, z + 0.014), (0.63, z + 0.014)]))
    marks.append((BLACK, inlay.rect(0.63, 1.63, 1.0, 1.66)))
    inlay.slab(p, WHITE, inlay.rect(0.58, 1.12, 1.22, 1.72), inlay.plane((0, 0.598, 0), (1, 0, 0), (0, 0, 1)), WALL * 3, marks)


@piece("BusShelter")
def bus_shelter():
    """A bus stop shelter: four posts, a roof with a slight fall, glazed back and end, a poster case, a bench, a route board and a sign."""
    p = Prop("GR_BusShelter_01")
    _frame_and_roof(p)
    _glazing(p)
    _poster(p)
    _bench(p)
    _route_panel(p)
    _bus(p)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Props")
