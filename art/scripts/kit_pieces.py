"""The toolbox and the table of the people kit's pieces. The pieces themselves are in kit_wardrobe_<group>.py, one function each, registered with @piece;
load() imports every such file, so adding pieces never means editing a shared one. A function returns a Piece: the stretches of the body it covers, what
it fills (two pieces that fill the same thing cannot be worn together), its layer, and a drawing function that takes the figure's measurements, so one
shirt fits every base and build. Its arguments are its colours, and their defaults are the piece's default colours.

The materials are one sided, so every open edge turns back inwards (a lip) and a skirt has a whole inner wall."""

import functools
import importlib
from dataclasses import dataclass
from pathlib import Path

from mathutils import Vector

from fresh_people import HEAD

SIDES = (("l", 1), ("r", -1))
SPINE = "spine_03"
# what lies under what: a higher layer is outside, and faces of a lower one that are wholly under it are dropped
LAYERS = {"skin": 0, "under": 1, "tucked": 2, "bottom": 3, "top": 4, "outer": 5, "worn": 6}
# how far off the skin each layer's cloth lies, so that an outer piece clears any inner one
UNDER_EASE, SHIRT_EASE, TROUSER_EASE, TOP_EASE, OUTER_EASE = .004, .010, .022, .029, .040
HAT_ROOM = .012              # hair under a hat is no thicker than this, and a hat is built to clear it
NO_HAT = 9.0
WARDROBE = {}                # name -> (group, function)


@dataclass
class Piece:
    draw: object                     # draw(figure, head) makes its faces
    covers: tuple = ()               # (part, from, to): the stretches of the body left out under it
    fills: tuple = ("accessory",)    # the slots or sockets it takes; the first is its slot
    layer: int = 6
    hat_line: float = NO_HAT         # headwear: how high above the chin hair still shows under it
    rise: float = 0.0                # footwear worn over trousers: its top
    name: str = ""
    group: str = ""


def piece(factory):
    """Register a piece function under its own name; its group is its file's (kit_wardrobe_<group>.py)."""
    group = factory.__module__.rsplit("_", 1)[-1]

    @functools.wraps(factory)
    def make(*args, **kwargs):
        made = factory(*args, **kwargs)
        made.name, made.group = factory.__name__, group
        return made

    if factory.__name__ in WARDROBE:
        raise ValueError(f"two pieces are called {factory.__name__}")
    WARDROBE[factory.__name__] = (group, make)
    return make


def load():
    """Import every wardrobe file and return the table: name -> function."""
    for path in sorted(Path(__file__).parent.glob("kit_wardrobe_*.py")):
        importlib.import_module(path.stem)
    return {name: make for name, (_group, make) in WARDROBE.items()}


def clashes(pieces):
    """The slots and sockets that more than one of these pieces wants."""
    taken = [name for worn in pieces for name in worn.fills]
    return sorted({name for name in taken if name != "accessory" and taken.count(name) > 1})


def steps(samples, lo, hi):
    """lo, hi and the body's own ring positions between them, so the piece bends where the skin does."""
    return [lo, *[v for v in samples if lo + .012 < v < hi - .012], hi]


def lip(figure, ring, centre, inset, shift, colour, weights):
    """Turn an open edge inwards: from the ring to a smaller one, a little back into the tube."""
    c, move = Vector(centre), Vector(shift)
    inner = [p + (c - p).normalized() * inset + move for p in ring]
    start = len(figure.s.faces)
    figure.s.loft([ring, inner], colour, weights, caps=(False, False))
    figure.s.aim(start, -Vector(shift))


def torso_tube(figure, zs, ease, colour, opening=None):
    """A garment's body from the one surface of torso and arms; returns it, for its sleeves or armholes (kit_body.Figure.upper)."""
    return figure.upper(zs, ease, colour, opening)


def armholes(figure, body, ease, colour):
    """A sleeveless garment's armholes: an edge turned in from each, down to the skin."""
    zs, _rows, group = body
    skin = figure.upper(zs, max(ease - .020, .002), colour, shown=lambda _a, _b: False)
    for sgn in (1, -1):
        figure.s.group = group
        outer, inner = figure.armhole(body, sgn), figure.armhole(skin, sgn)
        start = len(figure.s.faces)
        for k in range(len(outer)):
            t = (k + 1) % len(outer)
            figure.s.face((outer[k], outer[t], inner[t], inner[k]), colour)
        figure.s.aim(start, (sgn, 0, 0))


def square(x0, x1, z0, z1):
    """The corners (x, z) of an upright rectangle."""
    return ((x0, z0), (x1, z0), (x1, z1), (x0, z1))


def head_cover(f, head, chosen, colour, thick):
    """Turn some of the head's own faces into hair: push them out, close the edge, and drop the skin that was under them. Under a hat the hair is cut at
    the hat's line and lies thin, so that any hat fits any hair."""
    first, line = head["first"], head["hat"]
    if line < NO_HAT:
        thick = min(thick, HAT_ROOM)
    picked = []
    for i in range(first, head["skull"]):
        centre = sum((f.s.verts[v] for v in f.s.faces[i]), Vector()) / len(f.s.faces[i])
        if centre.z - head["chin"] < line and chosen(centre):
            picked.append(i)
    keep = set(picked)
    f.s.shell(first, lambda c, i: i in keep, colour, thick, HEAD)
    f.hidden.update(picked)
