"""Road signs: a sheet on a U-channel post, held by two bolts, with its face painted in the surface and a plain metal back
(docs/assets/briefs/containers-street.md). `sheet_on_post` is what a further sign needs: an outline and its markings.

Run through tools/build_site_assets.py, group "street_signs".
"""

from math import cos, pi, radians, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_inlay as inlay
import fresh_lib as lib
from fresh_lib import Prop, inset, lathe, prism

POST, SHEET, BOLT = "office_grey", "metal_galv", "metal_dark"
RED, WHITE, YELLOW, BLACK = "label_red", "label_white", "paint_yellow", "black"
FOOT = 2.13
THICK = 0.004
_CHANNEL = ((-0.035, 0.0), (0.035, 0.0), (0.035, 0.034), (0.026, 0.034), (0.026, 0.007), (-0.026, 0.007), (-0.026, 0.034),
            (-0.035, 0.034))

PIECES, piece = lib.registry()


def sheet_on_post(name, outline, base, marks, post_top, bolts):
    """A sign: the post to `post_top`, the sheet (outline and markings in (x, z)) in front of it, a bolt at each height in `bolts` with its
    nut inside the channel."""
    p = Prop(name)
    prism(p, POST, list(_CHANNEL), 0.0, post_top)
    inlay.slab(p, base, outline, inlay.plane((0, -THICK, 0), (1, 0, 0), (0, 0, 1)), THICK, marks, back_colour=SHEET)
    for z in bolts:
        lathe(p, BOLT, [(-THICK - 0.008, 0.013), (-THICK + 0.001, 0.013)], centre=(0.0, z), axis="y", n=6)
        lathe(p, BOLT, [(0.005, 0.012), (0.018, 0.012)], centre=(0.0, z), axis="y", n=6)
    return p


def _octagon(apothem, z):
    return inlay.regular(8, apothem / cos(pi / 8), 0.0, z, turn=22.5)


def _letters(z0, width, height, gap, stroke):
    """STOP in block letters of one stroke width, centred on x, as markings on a red face."""
    s, w, h, mid = stroke, width, height, height / 2
    left = -(4 * w + 3 * gap) / 2
    at = [left + i * (w + gap) for i in range(4)]

    def move(x, pts):
        return [(x + u, z0 + v) for u, v in pts]

    def cut_box(u0, v0, u1, v1, c):
        return [(u0 + c, v0), (u1 - c, v0), (u1, v0 + c), (u1, v1 - c), (u1 - c, v1), (u0 + c, v1), (u0, v1 - c), (u0, v0 + c)]

    ess = [(0, 0), (w, 0), (w, mid + s / 2), (s, mid + s / 2), (s, h - s), (w, h - s), (w, h), (0, h), (0, mid - s / 2),
           (w - s, mid - s / 2), (w - s, s), (0, s)]
    tee = [(0, h - s), (w / 2 - s / 2, h - s), (w / 2 - s / 2, 0), (w / 2 + s / 2, 0), (w / 2 + s / 2, h - s), (w, h - s), (w, h), (0, h)]
    bowl = h * 0.42
    pee = [(0, 0), (s, 0), (s, bowl), (w - 0.02, bowl), (w, bowl + 0.02), (w, h - 0.02), (w - 0.02, h), (0, h)]
    return [(WHITE, move(at[0], ess)), (WHITE, move(at[1], tee)), (WHITE, move(at[2], cut_box(0, 0, w, h, 0.036))),
            (RED, move(at[2], cut_box(s, s, w - s, h - s, 0.015))), (WHITE, move(at[3], pee)),
            (RED, move(at[3], inlay.rect(s, bowl + s, w - s, h - s)))]


@piece("Stop")
def stop():
    """A stop sign: an octagon, flat side up, 0.76 across the flats, with a white edge line and the word."""
    centre = FOOT + 0.38
    marks = [(WHITE, _octagon(0.362, centre)), (RED, _octagon(0.343, centre))] + _letters(centre - 0.125, 0.132, 0.25, 0.028, 0.036)
    return sheet_on_post("GR_Sign_Stop_01", _octagon(0.38, centre), RED, marks, FOOT + 0.74, (centre - 0.27, centre + 0.27))


@piece("Yield")
def yield_sign():
    """A yield sign: a triangle pointing down, white with a broad red border."""
    top = FOOT + 0.91 * sin(radians(60))
    outline = [(0.0, FOOT), (0.455, top), (-0.455, top)]
    marks = [(RED, inset(outline, 0.014)), (WHITE, inset(outline, 0.12))]
    return sheet_on_post("GR_Sign_Yield_01", outline, WHITE, marks, top - 0.02, (FOOT + 0.3, top - 0.06))


def _bend_arrow(cz, stroke=0.075):
    """An arrow that climbs and bends to the right, its shaft the same width all the way."""
    bx, bz, radius = 0.13, cz - 0.06, 0.2
    spine = [((-0.07, cz - 0.24), (1.0, 0.0))]                # points of the middle line with the direction to the shaft's left
    for deg in (180, 164, 148, 132, 115):
        a = radians(deg)
        spine.append(((bx + radius * cos(a), bz + radius * sin(a)), (-cos(a), -sin(a))))
    (ex, ez), _ = spine[-1]
    ahead = (sin(radians(115)), -cos(radians(115)))
    across = (ahead[1], -ahead[0])                            # to the right of the way the arrow points
    end = (ex + ahead[0] * 0.05, ez + ahead[1] * 0.05)
    spine.append((end, across))
    half = stroke / 2
    right = [(x + n[0] * half, z + n[1] * half) for (x, z), n in spine]
    left = [(x - n[0] * half, z - n[1] * half) for (x, z), n in spine]
    head = [(end[0] + across[0] * 0.09, end[1] + across[1] * 0.09), (end[0] + ahead[0] * 0.13, end[1] + ahead[1] * 0.13),
            (end[0] - across[0] * 0.09, end[1] - across[1] * 0.09)]
    return right + head + left[::-1]


def _diamond(half, z):
    return [(0.0, z - half), (half, z), (0.0, z + half), (-half, z)]


@piece("Curve")
def curve():
    """A curve warning: a yellow diamond with a black edge line and a bent arrow."""
    half = 0.76 / 2 ** 0.5
    centre = FOOT + half
    marks = [(BLACK, _diamond(half - 0.022, centre)), (YELLOW, _diamond(half - 0.048, centre)), (BLACK, _bend_arrow(centre))]
    return sheet_on_post("GR_Sign_Curve_01", _diamond(half, centre), YELLOW, marks, centre + half - 0.07,
                         (centre - 0.36, centre + 0.34))


if __name__ == "__main__":
    lib.run(PIECES, "Props")
