"""An ammo can, a crushed box, a parcel, a stack of boxes, a wrapped pallet load, a produce crate and a storage box
(docs/assets/briefs/containers-street.md).

Run through tools/build_site_assets.py, group "street_cartons".
"""

from math import radians
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_boxes
import fresh_inlay as inlay
import fresh_lib as lib
import fresh_pallets
import furniture_shapes as shapes
from fresh_lib import Prop, block, chamfered, frame, lathe, prism
from mathutils import Matrix, Vector

CARD, TAPE, DAMP, DARK = "tan", "crust", "fabric_brown", "black"
WHITE, INK, MARK, POST = "label_white", "black", "label_red", "label_blue"
ARMY, IRON, GALV = "roof_green", "metal_dark", "metal_galv"
WOOD, NAIL, LID, GLASS, WRAP = "wood_light", "metal_dark", "truck_blue", "clear_glass", "clear_glass"
HINGE = "hinge"

PIECES, piece = lib.registry()


@piece("AmmoCan")
def ammo_can():
    """A steel ammunition can: the lid hinged at one end, a clamp at the other and a handle folded flat on top."""
    p = Prop("GC_AmmoCan_01")

    def ring(hx, hy, z):
        return [(x, y, z) for x, y in chamfered(0, 0, hx, hy, 0.008)]

    rings = [ring(0.138, 0.068, 0.0), ring(0.138, 0.068, 0.155), ring(0.133, 0.063, 0.155), ring(0.133, 0.063, 0.006)]
    inlay.shell(p, rings, lambda i, k: ARMY, caps=(ARMY, ARMY))
    for y0, y1 in ((-0.071, -0.067), (0.067, 0.071)):
        block(p, ARMY, (-0.1, y0, 0.03), (0.1, y1, 0.042))
        block(p, ARMY, (-0.1, y0, 0.11), (0.1, y1, 0.122))
    block(p, IRON, (0.137, -0.022, 0.092), (0.146, 0.022, 0.112), cut=0.002)
    for y in (-0.018, 0.018):
        block(p, IRON, (0.1435, y - 0.004, 0.1), (0.1495, y + 0.004, 0.174))
    block(p, IRON, (0.1435, -0.022, 0.168), (0.1495, 0.022, 0.176))
    pivot = (-0.142, 0.0, 0.155)
    for y0, y1 in ((-0.055, -0.03), (0.03, 0.055)):
        lathe(p, IRON, [(y0 + 0.001, 0.007), (y1 - 0.001, 0.007)], centre=(pivot[0], pivot[2]), axis="y", n=8)
        block(p, IRON, (-0.142, y0, 0.138), (-0.135, y1, 0.152))
    with p.part("Lid", pivot=pivot, kind=HINGE, axis="y", limit=-115):
        prism(p, ARMY, chamfered(0.0, 0.0, 0.1415, 0.0715, 0.01), 0.155, 0.176, bevel=0.003)
        lathe(p, IRON, [(-0.03, 0.007), (0.03, 0.007)], centre=(pivot[0], pivot[2]), axis="y", n=8)
        for x in (-0.055, 0.055):
            block(p, IRON, (x - 0.012, -0.014, 0.175), (x + 0.012, 0.014, 0.182))
        inlay.bar(p, IRON, [(-0.055, 0.004, 0.182), (-0.055, -0.036, 0.182), (0.055, -0.036, 0.182), (0.055, 0.004, 0.182)], 0.0055, n=6)
    return p


def _on(corners, weights, out=(0, 0, 1), lift=0.0008):
    """A point of a triangle by weights, lifted off it on the side that faces `out`."""
    a, b, c = (Vector(q) for q in corners)
    normal = (b - a).cross(c - a).normalized()
    if normal.dot(Vector(out)) < 0:
        normal.negate()
    return a * weights[0] + b * weights[1] + c * weights[2] + normal * lift


def _crushed_walls():
    """The four creased walls of the sagging box as (colour, point names): each a fan of folded planes over a damp foot."""
    walls = (
        (["F0", "G0", "F1", "K", "T1", "T0"], "Cf", ["B0", "B1"]),
        (["F1", "G1", "F2", "T2", "M1b", "D", "M1a", "T1", "K"], "Cr", ["B1", "B2"]),
        (["F2", "G2", "F3", "T3", "T2"], "Cb", ["B2", "B3"]),
        (["F3", "G3", "F0", "T0", "M0", "T3"], "Cl", ["B3", "B0"]),
    )
    faces = []
    for i, (outline, crease, floor) in enumerate(walls):
        faces += [(CARD, [a, b, crease]) for a, b in zip(outline, outline[1:] + outline[:1])]
        faces.append((DAMP, [floor[0], floor[1], outline[2], f"G{i}", outline[0]]))
    return faces


def _sides(names):
    return zip(names, names[1:] + names[:1])


def _same_winding(faces):
    """The faces' point names, all wound the same way round: each takes the winding its neighbour across a shared edge asks for."""
    edges = {}
    for n, (_, names) in enumerate(faces):
        for a, b in _sides(names):
            edges.setdefault(frozenset((a, b)), []).append(n)
    wound, queue = {0: faces[0][1]}, [0]
    while queue:
        for a, b in _sides(wound[queue.pop()]):
            for n in [n for n in edges[frozenset((a, b))] if n not in wound]:
                other = faces[n][1]
                same_way = other[(other.index(a) + 1) % len(other)] == b
                wound[n] = other[::-1] if same_way else other
                queue.append(n)
    return wound


def _closed_skin(p, faces, pts):
    """Adds a closed skin with every face turned outwards (a direction per face goes wrong on a fold that leans back, and the box is then
    see-through there)."""
    wound = _same_winding(faces)
    volume = 0.0
    for names in wound.values():
        first = Vector(pts[names[0]])
        volume += sum(first.dot(Vector(pts[a]).cross(Vector(pts[b]))) for a, b in zip(names[1:], names[2:]))
    for n, names in wound.items():
        inlay.face(p, faces[n][0], [pts[name] for name in (names if volume > 0 else names[::-1])])


@piece("BoxCrushed")
def box_crushed():
    """A taped box that has given way at one corner: creased walls, the top seam split open, the foot dark with damp."""
    p = Prop("GC_Box_Crushed_01")
    pts = {
        "B0": (-0.23, -0.23, 0.0), "B1": (0.23, -0.23, 0.0), "B2": (0.23, 0.23, 0.0), "B3": (-0.23, 0.23, 0.0),
        "F0": (-0.23, -0.23, 0.045), "F1": (0.232, -0.232, 0.085), "F2": (0.23, 0.23, 0.05), "F3": (-0.23, 0.23, 0.035),
        "G0": (0.02, -0.232, 0.075), "G1": (0.233, 0.04, 0.038), "G2": (-0.05, 0.231, 0.062), "G3": (-0.231, -0.03, 0.055),
        "K": (0.246, -0.246, 0.14), "T0": (-0.23, -0.23, 0.33), "T1": (0.214, -0.21, 0.205), "T2": (0.228, 0.228, 0.305),
        "T3": (-0.23, 0.23, 0.325), "Cf": (0.06, -0.262, 0.175), "Cr": (0.262, -0.07, 0.16), "Cb": (0.0, 0.226, 0.19),
        "Cl": (-0.226, 0.0, 0.19), "M0": (-0.23, 0.0, 0.318), "M1a": (0.212, -0.016, 0.238), "M1b": (0.222, 0.016, 0.244),
        "D": (0.19, 0.0, 0.2), "Qa": (0.0, -0.004, 0.268), "Qb": (0.0, 0.004, 0.268),
    }
    faces = _crushed_walls() + [(DAMP, ["B0", "B1", "B2", "B3"])]
    top = (("T0", "T1", "Qa"), ("T0", "Qa", "M0"), ("T1", "M1a", "Qa"), ("M0", "Qb", "T3"), ("Qb", "T2", "T3"), ("Qb", "M1b", "T2"))
    faces += [(CARD, list(tri)) for tri in top]
    faces += [(DARK, list(tri)) for tri in (("M0", "Qa", "Qb"), ("Qa", "M1a", "D"), ("Qa", "D", "Qb"), ("Qb", "D", "M1b"))]
    _closed_skin(p, faces, pts)
    for tri, sign in (([pts[n] for n in ("T0", "Qa", "M0")], -1), ([pts[n] for n in ("M0", "Qb", "T3")], 1)):
        strip = [_on(tri, w) for w in ((0.0, 0.0, 1.0), (0.17, 0.0, 0.83), (0.12, 0.62, 0.26), (0.0, 0.72, 0.28))]
        if sign > 0:
            strip = [_on(tri, w) for w in ((1.0, 0.0, 0.0), (0.72, 0.28, 0.0), (0.24, 0.6, 0.16), (0.83, 0.0, 0.17))]
        inlay.face_towards(p, TAPE, strip, (0, 0, 1))
    left = (-1, 0, 0)
    for corner in ("T0", "T3"):                                       # the tape's end, folded down over the crease of the left wall
        tri = [pts[n] for n in ("M0", corner, "Cl")]
        inlay.face_towards(p, TAPE, [_on(tri, w, left) for w in ((1.0, 0.0, 0.0), (0.89, 0.11, 0.0), (0.45, 0.11, 0.44), (0.56, 0.0, 0.44))], left)
    return p


@piece("Parcel")
def parcel():
    """A flat parcel, taped both ways, with a blank label."""
    p = Prop("GC_Parcel_01")
    hx, hy, h = 0.18, 0.13, 0.12
    label = [(WHITE, inlay.rect(0.04, 0.035, 0.138, 0.09))]
    inlay.inlay(p, CARD, inlay.rect(-hx, -hy, hx, hy), inlay.plane((0, 0, h), (1, 0, 0), (0, 1, 0)), label)
    block_faces = (((0, -hy, 0), (1, 0, 0), hx), ((0, hy, 0), (-1, 0, 0), hx), ((hx, 0, 0), (0, 1, 0), hy), ((-hx, 0, 0), (0, -1, 0), hy))
    for origin, along, half in block_faces:
        inlay.inlay(p, CARD, inlay.rect(-half, 0, half, h), inlay.plane(origin, along, (0, 0, 1)))
    inlay.face_towards(p, CARD, [(-hx, -hy, 0), (hx, -hy, 0), (hx, hy, 0), (-hx, hy, 0)], (0, 0, -1))
    for half, t, plane in ((hx, 0.001, "y"), (hy, 0.0017, "x")):
        tape = [(-half - t, h - 0.055), (-half - t, h + t), (half + t, h + t), (half + t, h - 0.055),
                (half - t, h - 0.055), (half - t, h - t), (-half + t, h - t), (-half + t, h - 0.055)]
        prism(p, TAPE, tape, -0.024, 0.024, plane=plane)
    return p


def _glass_mark(z):
    """A 'fragile' wine glass."""
    return [(MARK, [(-0.04, z + 0.05), (0.04, z + 0.05), (0.028, z), (0.007, z - 0.015), (0.007, z - 0.055), (0.03, z - 0.065),
                    (-0.03, z - 0.065), (-0.007, z - 0.055), (-0.007, z - 0.015), (-0.028, z)])]


def _placed_box(p, size, at, turn, front, ends=()):
    """One taped box standing at `at`, turned `turn` degrees."""
    before = shapes.snapshot(p)
    fresh_boxes._box_into(p, size, front, ends)
    shapes.move_since(p, before, Matrix.Translation(Vector(at)) @ Matrix.Rotation(radians(turn), 4, "Z"))


@piece("BoxStack")
def box_stack():
    """Five taped boxes of three sizes piled up, each flat on the one below."""
    p = Prop("GC_BoxStack_01")
    small, medium, large = fresh_boxes.SMALL, fresh_boxes.MEDIUM, fresh_boxes.LARGE
    skin = 0.001                                                 # the tape a box stands on
    hole = [(INK, chamfered(0, large[2] - 0.13, 0.055, 0.019, 0.015))]
    _placed_box(p, large, (-0.235, 0.0, 0.0), 0, [(WHITE, inlay.rect(-0.02, 0.12, 0.16, 0.24))], hole)
    _placed_box(p, medium, (0.235, 0.0, 0.0), 0, fresh_boxes._arrows(0.08, 0.15, 0.09))
    _placed_box(p, small, (-0.235, 0.02, large[2] + skin), 5, _glass_mark(0.16))
    _placed_box(p, small, (0.245, -0.02, medium[2] + skin), -4, [(WHITE, inlay.rect(-0.14, 0.14, 0.02, 0.24)),
                                                                 (POST, inlay.rect(-0.14, 0.215, 0.02, 0.24))])
    _placed_box(p, small, (0.23, 0.0, medium[2] + small[2] + 2 * skin), 3, [(MARK, inlay.rect(-0.1, 0.1, 0.1, 0.2)),
                                                                           (WHITE, inlay.rect(-0.08, 0.14, 0.08, 0.16))])
    return p


def _load_marks(n, half, height):
    """A different label for each box of the load, 45 mm or more in from every edge."""
    wide, tall = min(0.08 + 0.011 * (n % 5), 2 * half - 0.09), 0.05 + 0.009 * (n % 4)
    u = (half - wide / 2 - 0.045) * (n * 3 % 7 - 3) / 3
    v = 0.045 + (height - tall - 0.09) * (n * 5 % 8) / 7
    marks = [(WHITE, inlay.rect(u - wide / 2, v, u + wide / 2, v + tall))]
    stripe = (INK, MARK, POST)[n % 3]
    marks.append((stripe, inlay.rect(u - wide / 2 + 0.008, v + 0.008 + 0.002 * (n % 3), u + wide / 2 - 0.008, v + 0.022)))
    return marks


def _load_box(p, n, width, depth, x, y, z, height):
    """One box of the load: card with its label on the faces that show, and the tape over its top."""
    before = shapes.snapshot(p)
    hw, hd = width / 2, depth / 2
    marks = _load_marks(n, hw, height)
    faces = (((0, -hd, 0), (1, 0, 0), hw, marks), ((0, hd, 0), (-1, 0, 0), hw, marks), ((hw, 0, 0), (0, 1, 0), hd, ()),
             ((-hw, 0, 0), (0, -1, 0), hd, ()))
    for origin, along, half, own in faces:
        inlay.inlay(p, CARD, inlay.rect(-half, 0, half, height), inlay.plane(origin, along, (0, 0, 1)), own)
    inlay.inlay(p, CARD, inlay.rect(-hw, -hd, hw, hd), inlay.plane((0, 0, height), (1, 0, 0), (0, 1, 0)),
                [(TAPE, inlay.rect(-hw, -0.024, hw, 0.024))])
    inlay.face_towards(p, CARD, [(-hw, -hd, 0), (hw, -hd, 0), (hw, hd, 0), (-hw, hd, 0)], (0, 0, -1))
    shapes.move_since(p, before, Matrix.Translation(Vector((x, y, z))))


def _wrap(p, hx, hy, z0):
    """Stretch film round the load: a thin clear skin with a ragged top edge."""
    tops = (1.215, 1.17, 1.235, 1.19, 1.225, 1.16, 1.22, 1.18, 1.23, 1.175, 1.21, 1.19)

    def loop(dx, dy):
        xs, ys = (-hx - dx, -(hx + dx) / 3, (hx + dx) / 3, hx + dx), (-hy - dy, -(hy + dy) / 3, (hy + dy) / 3, hy + dy)
        return ([(x, ys[0]) for x in xs[:3]] + [(xs[3], y) for y in ys[:3]] + [(x, ys[3]) for x in xs[:0:-1]]
                + [(xs[0], y) for y in ys[:0:-1]])

    outer, inner = loop(0.002, 0.002), loop(0.0, 0.0)
    rings = [[(x, y, z0) for x, y in inner], [(x, y, z0) for x, y in outer], [(x, y, top) for (x, y), top in zip(outer, tops)],
             [(x, y, top) for (x, y), top in zip(inner, tops)]]
    inlay.shell(p, rings + rings[:1], lambda i, k: WRAP)


@piece("PalletLoad")
def pallet_load():
    """A pallet with three layers of boxes laid like bricks, wrapped in stretch film."""
    p = Prop("GC_PalletLoad_01")
    fresh_pallets._pallet(p, fresh_pallets.NEW, nailed=False)
    width, depth, height, gap = 0.39, 0.33, 0.356, 0.004
    rows = (-depth - gap, 0.0, depth + gap)
    whole = [(x, width) for x in (-width - gap, 0.0, width + gap)]
    half = (width - gap) / 2
    edge = 1.5 * width + gap - half / 2
    bricked = [(-edge, half), (-(width + gap) / 2, width), ((width + gap) / 2, width), (edge, half)]
    n = 0
    for level, run in enumerate((whole, bricked, whole)):
        for y in rows:
            for x, wide in run:
                _load_box(p, n, wide, depth, x, y, fresh_pallets.HEIGHT + level * (height + 0.0005), height)
                n += 1
    _wrap(p, 1.5 * width + gap + 0.004, 1.5 * depth + gap + 0.004, fresh_pallets.HEIGHT)
    return p


def _slat(p, x0, x1, side, z0, z1):
    """A thin side slat with a nail at each end."""
    nails = [(NAIL, inlay.rect(u - 0.004, (z0 + z1) / 2 - 0.004, u + 0.004, (z0 + z1) / 2 + 0.004)) for u in (-0.234, 0.234)]
    inlay.slab(p, WOOD, inlay.rect(x0, z0, x1, z1), inlay.plane((0, side * 0.175, 0), (-side, 0, 0), (0, 0, 1)), 0.012, nails)


@piece("ProduceCrate")
def produce_crate():
    """A field crate of thin slats: solid ends with hand holes, gaps between the side slats, empty."""
    p = Prop("GC_ProduceCrate_01")
    hole = [chamfered(0.0, 0.215, 0.055, 0.018, 0.014)]
    for side in (-1, 1):
        inlay.slab(p, WOOD, inlay.rect(-0.165, 0.0, 0.165, 0.27), inlay.plane((side * 0.242, 0, 0), (0, side, 0), (0, 0, 1)), 0.016,
                   holes=hole)
        for z0, z1 in ((0.0, 0.065), (0.098, 0.163), (0.196, 0.262)):
            _slat(p, -0.25, 0.25, side, z0, z1)
    for y in (-0.132, -0.044, 0.044, 0.132):
        block(p, WOOD, (-0.23, y - 0.03, 0.01), (0.23, y + 0.03, 0.022))
    return p


def _latch(p, role, s):
    """A swinging latch at one end: hinged on a lug of the tub, hooked over the lid's rim."""
    pivot = (s * 0.306, 0.0, 0.25)

    def box(part_colour, x0, x1, y0, y1, z0, z1):
        block(p, part_colour, (min(s * x0, s * x1), y0, z0), (max(s * x0, s * x1), y1, z1))

    for y0, y1 in ((-0.075, -0.052), (0.052, 0.075)):
        box(LID, 0.278, 0.306, y0, y1, 0.242, 0.258)
        lathe(p, IRON, [(y0 + 0.001, 0.007), (y1 - 0.001, 0.007)], centre=(pivot[0], pivot[2]), axis="y", n=8)
    with p.part(role, pivot=pivot, kind=HINGE, axis="y", limit=s * 95):
        lathe(p, IRON, [(-0.0515, 0.007), (0.0515, 0.007)], centre=(pivot[0], pivot[2]), axis="y", n=8)
        box(LID, 0.304, 0.312, -0.05, 0.05, 0.25, 0.332)
        box(LID, 0.286, 0.304, -0.05, 0.05, 0.3245, 0.332)


@piece("StorageBox")
def storage_box():
    """A see-through tub under a coloured lid, held shut by a latch at each end."""
    p = Prop("GC_StorageBox_01")

    def ring(hx, hy, z):
        return [(x, y, z) for x, y in chamfered(0, 0, hx, hy, 0.03)]

    rings = [ring(0.262, 0.175, 0.0), ring(0.288, 0.2, 0.3), ring(0.283, 0.195, 0.3), ring(0.258, 0.171, 0.005)]
    inlay.shell(p, rings, lambda i, k: GLASS, caps=(GLASS, GLASS))
    frame(p, LID, chamfered(0, 0, 0.3, 0.21, 0.032), chamfered(0, 0, 0.282, 0.194, 0.028), 0.284, 0.306, bevel=0.002)
    prism(p, LID, chamfered(0, 0, 0.296, 0.206, 0.03), 0.3, 0.324, bevel=0.004)
    prism(p, LID, chamfered(0, 0, 0.21, 0.13, 0.025), 0.32, 0.33, bevel=0.003)
    for role, s in (("LatchLeft", -1), ("LatchRight", 1)):
        _latch(p, role, s)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Props")
