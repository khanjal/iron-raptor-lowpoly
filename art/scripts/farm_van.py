"""The delivery van in a federal agents' look: black, white letters painted into both sides and a small roof light bar.

Run:  blender --python art/scripts/farm_van.py
The van itself is fresh_vehicles.van(); this adds only the paint and the bar. The letters are faces of the side panel and of the
sliding door, so nothing stands proud, and they are laid out to read from outside on each side. No seal or badge.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_build
import fresh_lib as lib
import fresh_vehicles as fv
import props_lib
import vehicle_lamps as lamp

NAME = "GV_Van_Fbi_01"
BODY, LETTER, RED, BLUE = "black_b", "paint_white", "cloth_red", "book_blue"
TALL, WIDE, GAP = 0.46, 0.25, 0.085
LOW = 1.17                                      # between the two pressed ribs
LEFT_MIDDLE, DOOR_MIDDLE = 0.6, 0.03


def box(u0, u1, v0, v1):
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


def letter_shapes():
    """F, B and I in a WIDE x TALL cell each, (outline, counters), u running to the reader's right."""
    w, h, s = WIDE, TALL, 0.075
    f = [(0, 0), (s, 0), (s, h / 2 - s / 2), (w * 0.85, h / 2 - s / 2), (w * 0.85, h / 2 + s / 2), (s, h / 2 + s / 2), (s, h - s),
         (w, h - s), (w, h), (0, h)]
    b = [(0, 0), (w * 0.8, 0), (w, s), (w, h / 2 - s / 2), (w * 0.85, h / 2), (w * 0.97, h / 2 + s / 2), (w * 0.97, h - s),
         (w * 0.77, h), (0, h)]
    counters = [box(s, w - s, s, h / 2 - s / 2), box(s, w - s - 0.008, h / 2 + s / 2, h - s)]
    i = [(w * 0.18, 0), (w * 0.82, 0), (w * 0.82, s), (w / 2 + s / 2, s), (w / 2 + s / 2, h - s), (w * 0.82, h - s), (w * 0.82, h),
         (w * 0.18, h), (w * 0.18, h - s), (w / 2 - s / 2, h - s), (w / 2 - s / 2, s), (w * 0.18, s)]
    return ((f, []), (b, counters), (i, []))


def word(side, middle):
    """The inlay marks of "FBI" on the side x = side * something, centred at depth `middle`. A reader outside sees +y to the right
    on the side at +x and -y on the side at -x, so u is turned round with the side."""
    marks = []
    start = -(3 * WIDE + 2 * GAP) / 2
    for k, (outline, counters) in enumerate(letter_shapes()):
        at = start + k * (WIDE + GAP)

        def place(points, offset=at):
            return [(middle + side * (offset + u), LOW + v) for u, v in points]

        holes = [place(c) for c in counters]
        fills = [(LETTER, place(outline), holes)] + [(BODY, hole, []) for hole in holes]
        marks.append((place(outline), fills))
    return marks


def light_bar(p):
    z = fv.VAN_TOP + 0.05
    lib.block(p, "black", (-0.46, -1.16, z - 0.004), (0.46, -0.98, z + 0.035))
    for x0, x1, side, colour, glow in ((-0.45, -0.17, "R", RED, "red"), (0.17, 0.45, "L", BLUE, "blue")):
        with lamp.node(p, side, ((x0 + x1) / 2, -1.07, z + 0.033)):
            lib.block(p, colour, (x0, -1.15, z + 0.033), (x1, -0.99, z + 0.11), cut=0.02)
        lamp.marker(p, "Bar", side, ((x0 + x1) / 2, -1.07, z + 0.14), glow, 1.0, 0.05)
    with lamp.node(p, "C", (0.0, -1.07, z + 0.033)):
        lib.block(p, "office_grey", (-0.171, -1.14, z + 0.033), (0.171, -1.0, z + 0.095))
    lamp.marker(p, "Bar", "C", (0.0, -1.07, z + 0.12), "cool", 1.0, 0.03)


def fbi_van(name=NAME):
    p = fv.van(body=BODY, name=name)
    fv.inlay(p, 1, 0.98, *word(1, LEFT_MIDDLE))
    door = p.groups["SideDoor"]
    with p.part("SideDoor", pivot=door["pivot"], kind="slide", axis="y", limit=fv.SLIDE_RUN):
        fv.inlay(p, -1, 1.025, *word(-1, DOOR_MIDDLE))
    light_bar(p)
    return p


if __name__ == "__main__":
    fresh_build.MODELS[NAME] = fbi_van
    _, coll = fresh_build.build(NAME)
    lib.common.export_fbx(coll, f"Assets/Art/Global/Vehicles/Van/{NAME}.fbx")
    props_lib.write_interactions()
