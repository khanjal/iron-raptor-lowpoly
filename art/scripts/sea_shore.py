"""Things washed up or growing by the shore (metres): a pearl, a message in a bottle, a mermaid's purse, dried seaweed (still) and a kelp plant
(Idle: it sways). Sizes and details are in docs/assets/briefs/sea-life.md."""

from math import cos, pi, radians, sin

import sea_forms as F
import sea_gear as G
import sea_rig
import sea_shapes as S

V, TAU = S.V, 2 * pi

PAPER, GLASS = "paper", "clear_glass"
CASE, CASE_RIM = "dark_brown", "bark"
WEED, WEED_DARK, WEED_PALE, BLADDER = "mould", "dark_brown", "fabric_mustard", "golden"
GOLDEN = pi * (3 - 5 ** .5)


def pearl(ident):
    sea = S.Sea(ident, .008)
    sea.centred = True
    profile = [(.004 * sin(pi * k / 8), -.004 * cos(pi * k / 8)) for k in range(9)]
    G.solid(sea, S.BODY, G.turned(profile, 14, lambda k: "porcelain" if k < 4 else "egg_white", "Z", (0, 0, .004)))
    return sea


def message_bottle(ident):
    """A corked glass bottle on its side with a rolled, tied paper in it."""
    sea = S.Sea(ident, .29)
    sea.centred = True
    glass = [(0, -.130), (.030, -.140), (.037, -.130), (.037, .035), (.031, .060), (.016, .082), (.0125, .095), (.0125, .128), (.016, .130),
             (.016, .137), (0, .137)]
    G.solid(sea, S.BODY, G.turned(glass, 16, lambda k: GLASS, "X", (0, 0, .037)))
    cork = [(0, .122), (.0105, .122), (.0118, .156), (0, .156)]
    G.solid(sea, "cork", G.turned(cork, 10, lambda k: "wood_light", "X", (0, 0, .037)))
    roll = [(0, -.108), (.007, -.104), (.0145, -.105), (.0145, .022), (.007, .021), (0, .026)]
    G.solid(sea, "paper", G.turned(roll, 12, lambda k: "tan" if k in (0, 4) else PAPER, "X", (0, 0, .0165)))
    G.hoop(sea, "string", (-.040, 0, .0165), .0147, .0016, "fabric_red", "X")
    return sea


def egg_case(ident):
    """A skate's egg case: a flat leathery pouch with a horn at each corner."""
    sea = S.Sea(ident, .15)
    sea.centred = True
    rings = []
    for x, wide, thick in ((-.047, .022, .0025), (-.040, .030, .0060), (-.022, .030, .0100), (0, .028, .0115), (.022, .030, .0100),
                           (.040, .030, .0060), (.047, .022, .0025)):
        rings.append([V((x, y, .0115 + z)) for y, z in ((-wide, 0), (-wide * .72, thick * .8), (0, thick), (wide * .72, thick * .8), (wide, 0),
                                                        (wide * .72, -thick * .8), (0, -thick), (-wide * .72, -thick * .8))])
    sea.add(S.loft(S.BODY, rings, lambda i, j: CASE_RIM if j in (0, 3, 4, 7) else CASE, on=""))
    for i, (x, y) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        path = ((x * .040, y * .022, .0115), (x * .060, y * .030, .009), (x * .078, y * .030, .006), (x * .092, y * .018, .004))
        G.bar(sea, f"horn{i}", path, (.0060, .0040, .0026, .0012), CASE, 5)
    return sea


def _ribbon(sea, name, path, widths, thick, colour, on, skin=None, flat=None):
    """A leaf or frond: a thin closed strip along the path, `widths` half widths, its edges crimped. `flat` is the direction its width runs
    (else level, square to the path)."""
    rings = []
    for i, (p, w) in enumerate(zip(path, widths)):
        ahead = path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]
        side = (flat or S.Z.cross(ahead)).normalized()
        up = ahead.cross(side).normalized()
        up = up if up.z >= 0 else -up
        crimp = up * (w * .22 if i % 2 else -w * .22)
        rings.append([p - side * w + crimp, p + up * thick, p + side * w + crimp, p - up * thick])
    sea.add(S.loft(name, rings, lambda i, j: colour, on=on), skin)


def dried_seaweed(ident):
    """A tangle of wrack left on the sand: flat forked fronds with bladders, from one holdfast."""
    sea = S.Sea(ident, .55)
    sea.centred = True
    sea.add(F.ball(S.BODY, V((0, 0, .012)), .017, "bark", "", 10))
    fronds = ((0, .30, 1.9), (28, .23, -1.6), (66, .33, 1.3), (175, .25, -2.0), (205, .31, 1.7), (232, .20, -1.2), (330, .27, 1.5), (115, .17, -1.8))
    for k, (degrees, length, curl) in enumerate(fronds):
        a = radians(degrees)
        level = .0045 + .0022 * k
        path = [V((0, 0, level))]
        for i in range(1, 8):
            bend = a + curl * .45 * sin(pi * i / 3.5)
            path.append(path[-1] + V((cos(bend), sin(bend), 0)) * (length / 7))
        colour = (WEED_DARK, WEED)[k % 2]            # not the holdfast's bark
        _ribbon(sea, f"frond{k}", path, (.006, .014, .019, .016, .022, .017, .013, .004), .0022, colour, S.BODY)
        fork = path[3] + (path[5] - path[3]).cross(S.Z) * .55 * (1 if k % 2 else -1)
        _ribbon(sea, f"fork{k}", [path[3], path[3].lerp(fork, .55), fork], (.010, .012, .003), .0017, colour, f"frond{k}")
        if k % 2 == 0:
            sea.add(F.ball(f"bladder{k}", path[5] + V((0, 0, .006)), .011, BLADDER, f"frond{k}", 8))
    return sea


# ----------------------------------------------------------------------------------------------------------------------
# Kelp: a holdfast, a stalk and long crimped blades, each on a float; it sways from the bottom up
# ----------------------------------------------------------------------------------------------------------------------
LEVELS = (.10, .45, .80, 1.12)
BONES = [f"Sway{i}" for i in range(len(LEVELS))]


def _by_height(co):
    if co.z < LEVELS[0]:
        return sea_rig.rigid(sea_rig.BODY_BONE)(co)              # the foot of the stalk stays in the holdfast
    return sea_rig.between(LEVELS, BONES, co.z)


def _stalk_at(z):
    return V((.035 * sin(z * 4.2), .028 * sin(z * 3.1), z))


def _holdfast(sea):
    for k in range(9):
        a = k * TAU / 9
        out = V((cos(a), sin(a), 0))
        reach = .13 if k % 2 else .10
        path = (_stalk_at(.085), out * (reach * .5) + V((0, 0, .050)), out * reach + V((0, 0, .010)))
        G.bar(sea, f"root{k}", path, (.016, .012, .007), CASE_RIM, 4)
        sea.shells[-1].skin = sea_rig.rigid(sea_rig.BODY_BONE)


def _blade(sea, k, z, length):
    a = k * GOLDEN
    out = V((cos(a), sin(a), 0))
    root = _stalk_at(z)
    float_at = root + out * .038 + V((0, 0, .022))
    G.bar(sea, f"stem{k}", (root, float_at), .006, CASE_RIM, 4)
    sea.shells[-1].skin = _by_height
    sea.add(F.ball(f"float{k}", float_at, .020, BLADDER, f"stem{k}", 8), _by_height)
    path = [float_at]
    for i in range(1, 9):
        lean = radians(58 - 5.5 * i)
        path.append(path[-1] + (out * sin(lean) + S.Z * cos(lean)) * (length / 8))
    widths = (.009, .032, .052, .062, .060, .052, .040, .024, .004)
    _ribbon(sea, f"blade{k}", path, widths, .0026, WEED if k % 3 else WEED_PALE, f"float{k}", _by_height, out.cross(S.Z) + out * (.45 if k % 2 else -.45) + S.Z * .3)


def _sway(p, t):
    for i, bone in enumerate(BONES):
        lag = TAU * t - i * .9
        p.turn(bone, S.X, 3.2 * sin(lag))
        p.turn(bone, S.Y, 2.2 * cos(lag))


def kelp(ident):
    sea = S.Sea(ident, 1.5)
    sea.centred = True
    parent = sea_rig.BODY_BONE
    for name, z in zip(BONES, LEVELS):
        sea.bones.append((name, _stalk_at(z), parent))
        parent = name
    stalk = [_stalk_at(.05 + 1.20 * i / 12) for i in range(13)]
    G.bar(sea, S.BODY, stalk, tuple(.022 - .0011 * i for i in range(13)), CASE_RIM, 6)
    sea.shells[-1].skin = _by_height
    _holdfast(sea)
    for k in range(13):
        _blade(sea, k, .22 + .081 * k, .46 - .010 * k)
    sea.clips = [("Idle", _sway, 144, sea_rig.FPS)]
    return sea
