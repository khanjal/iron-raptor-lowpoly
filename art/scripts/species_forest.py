"""The forest animals of the campground map (docs/assets/briefs/forest-animals.md): the coyote, drawn as the dogs are, with a head and a coat of its own.

    FOREST  ->  {species key: species dict} (see species.py for the format)

Each zone of the coyote's coat has a swatch of its own, so a preset recolours a whole zone.
"""

import math

import pet_shapes as ps
import species_farm_dog
from pet_shapes import ring

# the tail hangs low and nearly straight down, a little back, thickest in its middle (species_farm_dog.TAILS' format)
species_farm_dog.TAILS["low"] = ((-2.0, 0, 3.0), (3.0, -4.0, 5.0), (6.5, -11.5, 7.2), (9.5, -20.0, 7.4), (11.5, -29.0, 5.7), (13.0, -36.0, 1.0))

# A buff-grey back  N the darker stripe along the spine and the cross at the shoulders  G the tail's dark mark  S tan sides and upper legs  L the rust on the outside
# of the lower legs  C cream belly, chest and throat  M muzzle and brow  R the ears' rusty backs  F their pale linings  P pale paws and inner legs  T tail
# U its underside  I its tip  (E, K, H and Q are the eyes', nose's and mouth's)
_COLOURS = {"A": "wood_grey", "N": "dead_wood", "G": "dark_brown", "S": "tan", "L": "egg_brown", "C": "cream", "M": "tan_c", "R": "copper", "F": "cream",
            "T": "khaki_dark", "U": "tan_d", "I": "black", "P": "laminate", "E": "paint_yellow"}
_HEAD_ROWS = ["AASCC", "MMSSC", "MSSCC", "MMSCC", "MMCCC", "MMCCC"]
# the legs' lower planes, drawn for the left leg: rust on the outer side, pale on the inner, the flank's tan before and behind
_SHIN = "LSSPPSSL"
_TABLE = species_farm_dog._coat(
    _COLOURS, ["AASCC"] * 7, ["AASCC", "AASCC"], _HEAD_ROWS, ["S", "S", _SHIN, _SHIN, "P", "P"], ["S", "S", _SHIN, _SHIN, _SHIN, "P", "P"],
    ["TTTUUT"] * 4 + ["I"], ["SRSS", "SRSS", "SRSS"], body_caps="CS", head_caps="AC")

# The trunk's coat at each ring from the breast to the croup, counted in facet rows down from the spine (top, two of the upper bevel, two of the side, the lower
# bevel, the belly): how many are the saddle, and where the cream underneath begins. The tan flank lies between. Neither edge moves by more than one row from a
# ring to the next, and the facet in which it moves is parted along its diagonal, so each edge is one slanting line: the saddle's from the shoulder up to the hip,
# the cream's down to a point towards the flank.
_SADDLE_ROWS = (3, 3, 3, 4, 5, 5, 4, 4, 4, 3, 3, 3, 2, 2, 2)
_CREAM_FROM = (3, 3, 4, 5, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6)
_CROSS = 4                              # the stretch at the shoulders that the dark cross runs down


def _facet(i, row):
    """The colour of the facet `row` rows below the spine in stretch i: a letter, or (above, below, way) where an edge of the coat crosses it."""
    (s0, s1), (c0, c1) = _SADDLE_ROWS[i:i + 2], _CREAM_FROM[i:i + 2]
    if row < min(s0, s1):
        return "A"
    if row < max(s0, s1):
        return "A", "S", "up" if s1 < s0 else "down"
    if row < min(c0, c1):
        return "S"
    if row < max(c0, c1):
        return "S", "C", "down" if c1 > c0 else "up"
    return "C"


def _stretch(i):
    """A stretch as the fine trunk's twelve planes, from the left upper bevel down to the belly and back up to the top."""
    top, u1, u2, s1, s2, low, belly = (_facet(i, row) for row in range(7))
    if i == _CROSS:
        top, u1 = "N", ("N", "A", "down")
    return u1, u2, s1, s2, low, belly, low, s2, s1, u2, u1, top


_SADDLE = (*map(_stretch, range(len(_SADDLE_ROWS) - 1)),)
_HEAD = 1.15                             # the dogs' head factor
_SKULL, _MUZZLE, _STOP, _DEPTH = (8.0, 13.0), (10.4, 3.6, 6.4), 2.6, (0.68, 0.34)


def _head_rings(face):
    """The dogs' skull, run into a muzzle that leaves it deep, drops through a gentle stop and tapers to the nose."""
    skull_height = _SKULL[1]
    up = skull_height * 0.58
    low, bridge = up - skull_height, up - 0.6 - _STOP
    length = _MUZZLE[0]
    hy, hz = face[1].y - 0.4 * _HEAD, face[1].top - up * _HEAD

    def h(forward, top, bottom, width, **kw):
        return ring(hy - forward * _HEAD, hz + top * _HEAD, hz + bottom * _HEAD, width * _HEAD, **kw)

    return [*face[:3],
            h(7.8, bridge + 1.1, low + 0.6, 5.7, tw=0.48, bw=0.56, up=0.68, lo=0.30),
            h(10.0, bridge, bridge - 9.2, 4.6, tw=0.50, bw=0.60, up=0.70, lo=0.30),
            h(14.8, bridge - 0.4, bridge - 6.7, 3.85, tw=0.54, bw=0.62, up=0.70, lo=0.32),
            h(8.8 + length, bridge - 1.0, bridge - 1.0 - _DEPTH[1] * skull_height, 3.0, tw=0.56, bw=0.62, up=0.70, lo=0.34)]


def _roof(head, x, y):
    """The height of the head's upper surface x cm out from the middle at y: the flat top, then the upper bevel (plain arithmetic: species.py imports this module
    without Blender)."""
    r = ps.ring_at(head, y)
    shoulder, flat = r.bottom + r.up * (r.top - r.bottom), r.w * r.tw
    return r.top - (r.top - shoulder) * min(1.0, max(0.0, (x - flat) / (r.w - flat)))


def _ears(head):
    """Upright ears a quarter shorter than the drawn ones, their broad base sunk into the skull."""
    crown = head[1]
    middle, top = crown.y - 0.8, crown.top

    def seat(x, y):
        return x, y, _roof(head, x, y) - 1.2

    base = (seat(8.2, middle - 2.2), seat(7.4, middle + 2.0), seat(2.4, middle + 2.6), seat(2.0, middle - 2.4))
    return [base, ((5.9, middle + 0.2, top + 4.2), (2.7, 0.1, -0.8), (0.15, 1.1, 0.1)), ((6.8, middle + 0.4, top + 10.4), (0.35, 0, 0), (0, 0.3, 0))]


def _eyes(head):
    """Small almond eyes, slanted, cut into the face well inside its outline, so that face shows outside each from the front."""
    up = _SKULL[1] * 0.58
    hy, hz = head[1].y - 0.4 * _HEAD, head[1].top - up * _HEAD
    return {"x": 3.35 * _HEAD, "y": hy - 4.6 * _HEAD, "z": hz + (up - 4.2) * _HEAD, "out": 22, "up": 12, "w": 1.12, "h": 0.78, "almond": 0.45, "slant": 18,
            "rim": 0.34, "rim_c": "K", "iris": "E", "pupil": (0.45, 0.75), "glint": 0.34, "inlaid": True}


def _tear_lines(e):
    """A dark line from each eye's inner corner down towards the nose: paint_face's face_marks, aimed the way the eye looks."""
    out, lift = math.radians(e["out"]), math.radians(e["up"])
    look = (math.sin(out) * math.cos(lift), -math.cos(out) * math.cos(lift), math.sin(lift))
    x, y, z = e["x"] - e["w"], e["y"], e["z"] - 0.2
    return [(((x + 0.25, y, z + 0.25), (x - 1.3, y - 1.6, z - 1.3), (x - 1.55, y - 1.6, z - 1.7), (x - 0.05, y, z - 0.4)), look, "K")]


def _sunk(front):
    """The front legs' two upper rings drawn in under the narrow chest, so nothing of them pokes out of its pale front."""
    (z0, dy0, hx0, hd0, off0), (z1, dy1, hx1, hd1), *rest = front["profile"]
    upper = [(z0, dy0 + 0.8, hx0 * 0.72, hd0 * 0.75, off0 - 0.6), (z1, dy1 + 0.8, hx1 * 0.80, hd1 * 0.80, -1.0)]
    return {**front, "profile": [*upper, *rest]}


def _collar(rows):
    """The neck's root drawn in, so its tan sides stay inside the pale chest."""
    y, z, width, *rest = rows[0]
    return [(y, z, width * 0.88, *rest), *rows[1:]]


def _coyote():
    d = species_farm_dog._dog_drawing(
        leg=28.0, length=1.15, width=0.86, neck=(11.0, 14.0), neck_w=1.02, ruff=1.20, skull=_SKULL, muzzle=_MUZZLE, stop=_STOP, depth=_DEPTH, cheek=1.04,
        ears="up", ear_k=1.10, ear_inner=("F", 0.60), tail="low", tail_k=0.95, thick=0.86, eye=0.92, nose=0.78, iris=True)
    head = _head_rings(d["head"])
    eyes, lip = _eyes(head), species_farm_dog._mouth([head[4], head[-1]], _HEAD, d["nose"][1])
    corner = lip["front"][1]
    lip.update(low=corner - 0.05, back=(lip["back"][0], corner - 0.35))          # a flat line: no smile from the front
    rings, _ = ps.more_rings(d["body"])
    tail = d["tail"]
    d.update(bones_head=d["head"], bones_ear=d["ears"][0], head=head, head_fine=(0,), ears=_ears(head), eyes=eyes, face_marks=_tear_lines(eyes), lip=lip,
             body_planes=list(_SADDLE), body_ridges=[(rings[1].y, rings[-1].y, 1.6, (0, 0, 1), "N")],
             tail_ridges=[(tail[2][0], tail[3][0] + 6.0, 1.4, (0, 0.7, 0.7), "G")], front=_sunk(d["front"]), neck=_collar(d["neck"]),
             one_sided_legs=True)
    return d


COYOTE = species_farm_dog._dog("Coyote", _coyote(), 1.02, _TABLE["colours"], _TABLE["table"])

FOREST = {"coyote": COYOTE}
UNFINISHED = ("coyote",)                 # still being drawn: built and audited only when a run names it
