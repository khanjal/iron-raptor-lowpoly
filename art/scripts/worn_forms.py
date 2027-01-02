"""The shapes that worn things are made round and fitted by: plain numbers, no Blender, so the models (worn_*.py), the table of wear points
(tools/wear_points.py) and the tests all use the same ones.

Everything is in metres in the item's own space, drawn as the scripts draw: the front is -Y, up is +Z, +X is the wearer's left. The origin is the wear
point. The sizes are those of GP_FbiAgent_01, whose scale is 1 at every wear point."""

from math import cos, pi, sin

REFERENCE = "GP_FbiAgent_01"
SIDES = 16                                   # of a hat's ring; column 0 is the front
HEAD_X, HEAD_Y, HEAD_BOX = .140, .158, 2.5   # the room inside a hat at its line: half width, half depth, and how boxy its outline is
# how much of that room is left at each height over the hat line
HEAD_ROOM = ((0.0, 1.0), (.050, 1.0), (.080, .955), (.105, .85), (.125, .66), (.138, .40), (.145, 0.0))

EAR_X = .118                                 # the inner face of an ear pad, from the middle of the head
BAND_X, BAND_Z, BAND_BOX = .136, .206, 3.0   # the room under a headband: half width at the ears, height over them
LOBE_X = .1203                               # the outer face of an earlobe, from the middle of the head

NECK_Y = .050                                # the front of a collar, from the middle of the neck
# a lanyard's left strand, from the nape round the neck and down the chest; the two strands meet at the clip
STRAND = ((0.0, .068, .014), (.040, .058, .018), (.068, .020, .018), (.078, -.030, .012), (.078, -.072, -.010), (.072, -.108, -.050), (.063, -.140, -.100),
          (.050, -.160, -.150), (.034, -.177, -.200), (.016, -.180, -.245), (0.0, -.180, -.275))
CARD = ((.0, -.178, -.300), (.030, -.178, -.300), (.0, -.180, -.390), (.030, -.180, -.390))          # the back of the card that hangs on it
# a shoulder strap of a pack, from the pack's top over the shoulder, down the chest and back under the arm
STRAP = ((.085, .016, -.070), (.087, -.022, -.026), (.090, -.072, .008), (.092, -.130, .016), (.093, -.190, .014), (.095, -.240, .000), (.098, -.284, -.042),
         (.103, -.318, -.100), (.112, -.342, -.165), (.130, -.350, -.215), (.166, -.336, -.262), (.206, -.285, -.296), (.226, -.200, -.318), (.220, -.110, -.336),
         (.186, -.030, -.352), (.140, .014, -.362))
STRAP_MIDDLE = (.060, -.170, -.170)          # what the strap goes round: its flat side faces away from here
WRIST = .039                                 # a cuff's half width at the wrist


def table(rows, at):
    """The value between two rows of (at, value)."""
    if at <= rows[0][0]:
        return rows[0][1]
    for (low, a), (high, b) in zip(rows, rows[1:]):
        if at <= high:
            return a + (b - a) * (at - low) / (high - low)
    return rows[-1][1]


def _box(value, power):
    return abs(value) ** (2 / power) * (1 if value >= 0 else -1)


def outline(scale=1.0, z=0.0, n=SIDES, lift=0.0):
    """A ring of the head's room, scaled: counter-clockwise seen from above, its first point at the front. lift raises the front and lowers the back."""
    out = []
    for k in range(n):
        turn = 2 * pi * k / n - pi / 2
        x, y = HEAD_X * scale * _box(cos(turn), HEAD_BOX), HEAD_Y * scale * _box(sin(turn), HEAD_BOX)
        out.append((x, y, z - lift * y / HEAD_Y))
    return out


def arch(half=BAND_X, top=BAND_Z, steps=14, low=0.0):
    """The inside of a headband from the right ear over the head to the left one: points (x, 0, z); low: where on the way up it starts (0 to 1)."""
    turns = [pi * (1 - low) - pi * (1 - 2 * low) * k / steps for k in range(steps + 1)]
    return [(half * _box(cos(t), BAND_BOX), 0.0, top * _box(sin(t), BAND_BOX)) for t in turns]


def head_need(points):
    """The least scale at which the head's room holds every point (x, y, z over the hat line)."""
    low, high = .5, 1.6
    while high - low > .0005:
        scale = (low + high) / 2
        if all(_held(x / scale, y / scale, z / scale) for x, y, z in points):
            high = scale
        else:
            low = scale
    return high


def _held(x, y, z):
    room = table(HEAD_ROOM, z)
    return room > 0 and (abs(x) / (HEAD_X * room)) ** HEAD_BOX + (abs(y) / (HEAD_Y * room)) ** HEAD_BOX <= 1


def band_need(points):
    """The least scale at which a headband passes over every point (x, z over the ears)."""
    return max(((abs(x) / BAND_X) ** BAND_BOX + (max(z, 0) / BAND_Z) ** BAND_BOX) ** (1 / BAND_BOX) for x, z in points)


def away(points, middle):
    """The way a flat strap along these points faces: from its middle, square to its run."""
    out = []
    for i, here in enumerate(points):
        before, after = points[max(i - 1, 0)], points[min(i + 1, len(points) - 1)]
        run = [b - a for a, b in zip(before, after)]
        way = [a - b for a, b in zip(here, middle)]
        along = sum(a * b for a, b in zip(run, way)) / sum(a * a for a in run)
        way = [w - along * r for w, r in zip(way, run)]
        long = sum(w * w for w in way) ** .5
        out.append(tuple(w / long for w in way))
    return out
