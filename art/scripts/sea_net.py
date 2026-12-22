"""A heap of fishing net (metres), still: slumped folds of diamond mesh, each a rounded ridge lying on the sand, with the head rope and its
cork floats wandering over and round them. Sizes are in docs/assets/briefs/sea-life.md."""

from math import cos, pi, sin

import sea_gear as G
import sea_shapes as S
import sea_shells

V = S.V

CORE, MESH = "roof_green", "trailer_teal"
RIM = "head_rope"
STATIONS, ARC = 9, 6
# each fold: the spine across the sand (three points), its half width and its height
FOLDS = (
    (((-.40, -.04), (-.08, .10), (.30, .02)), .135, .150),
    (((-.30, -.22), (.04, -.10), (.36, -.21)), .110, .118),
    (((-.20, .24), (.12, .19), (.40, .14)), .095, .100),
    (((-.44, .16), (-.27, -.02), (-.10, -.25)), .085, .085),
)
ROPE_WAY = ((-.45, .02), (-.36, .23), (-.14, .29), (.02, .13), (.20, .30), (.42, .22), (.34, .09), (.45, -.08), (.40, -.27),
            (.17, -.21), (.02, -.30), (-.16, -.19), (-.05, .01), (-.27, -.15), (-.43, -.16))
FLOATS_AT = (1, 4, 7, 10, 13)


def _spine(fold, u):
    """The point of a fold's spine at u (0 to 1), and the way across it."""
    a, b, c = (V((x, y, 0)) for x, y in FOLDS[fold][0])
    bend = b * 2 - (a + c) / 2                                   # the spine runs through its middle point
    at = a * (1 - u) ** 2 + bend * (2 * u * (1 - u)) + c * u * u
    ahead = (bend - a) * (1 - u) + (c - bend) * u
    return at, V((-ahead.y, ahead.x, 0)).normalized()


def _size(fold, u):
    """Half width and height there: full along the middle, drawn down at the ends, the edge uneven."""
    swell = max(.06, sin(pi * (.03 + .94 * u)) ** .8)
    _, wide, high = FOLDS[fold]
    return wide * swell * (1 + .16 * sin(11 * u + 2 * fold)), high * swell * (1 + .12 * sin(7 * u + fold))


def _on_fold(fold, u, a, out=0.0):
    """A point of the ridge: a from 0 (one edge on the sand) over the top to pi."""
    at, across = _spine(fold, u)
    wide, high = _size(fold, u)
    foot = .0012 * fold                                          # no two folds lie in one plane
    return at + across * ((wide + out) * cos(a)) + V((0, 0, foot + (high + out) * sin(a) ** .8))


def _core(fold):
    rows = [[_on_fold(fold, i / (STATIONS - 1), pi * j / (ARC - 1)) for j in range(ARC)] for i in range(STATIONS)]
    return S.loft(S.BODY if fold == 0 else f"fold{fold}", rows, lambda i, j: CORE, on="" if fold == 0 else S.BODY)


def _mesh_point(fold, i, j):
    """The core's own corner (station i, arc j), just clear of it."""
    return _on_fold(fold, i / (STATIONS - 1), pi * min(max(j, .12), ARC - 1.12) / (ARC - 1), .0022) + V((0, 0, .0012))


def _cords(sea, fold):
    """The diamond mesh over a fold: cords along the diagonals of the core's faces, slanting both ways."""
    host = S.BODY if fold == 0 else f"fold{fold}"
    for way in (1, -1):
        for start in range(-ARC + 2, STATIONS + ARC - 2, 2):
            path = [_mesh_point(fold, start + way * j, j) for j in range(ARC) if 0 <= start + way * j < STATIONS]
            if len(path) > 1:
                G.bar(sea, f"cord{fold}_{start + ARC}_{way + 1}", path, .0032, MESH, 3, host)


def _surface(x, y):
    """The height of the heap at (x, y), 0 off it."""
    best = 0.0
    for fold in range(len(FOLDS)):
        for i in range(25):
            u = i / 24
            at, _ = _spine(fold, u)
            wide, high = _size(fold, u)
            near = ((x - at.x) ** 2 + (y - at.y) ** 2) / wide ** 2
            if near < 1:
                best = max(best, high * (1 - near) ** .4)
    return best


def _curve(a, b, c, d, t):
    """The smooth curve through b and c (Catmull-Rom)."""
    return (b * 2 + (c - a) * t + (a * 2 - b * 5 + c * 4 - d) * t ** 2 + (b * 3 - a - c * 3 + d) * t ** 3) / 2


def _rope_path():
    """The head rope: a smooth line through the waypoints, laid on the heap."""
    way = [V((x, y, 0)) for x, y in ROPE_WAY]
    way = [way[0]] + way + [way[-1]]
    flat = [_curve(*way[i:i + 4], k / 3) for i in range(len(way) - 3) for k in range(3)] + [way[-1]]
    return [V((p.x, p.y, _surface(p.x, p.y) + .009)) for p in flat]


def net_heap(ident):
    sea = S.Sea(ident, .92)
    sea.centred = True
    for fold in range(len(FOLDS)):
        sea.add(_core(fold))
        _cords(sea, fold)
    path = _rope_path()
    sea.add(sea_shells.tube(RIM, path, [.008] * len(path), (G.ROPE,), 4, S.BODY))
    profile = [(.0065, -.034), (.025, -.029), (.030, 0.0), (.025, .029), (.0065, .034)]
    for k, i in enumerate(FLOATS_AT):
        at, along = path[3 * i], path[3 * i + 1] - path[3 * i - 1]
        axis = "X" if abs(along.x) > abs(along.y) else "Y"
        faces = G.turned(profile, 8, lambda n: G.CORK_DARK if n == 4 else G.CORK, axis, at, loop=True)
        G.solid(sea, f"float{k}", faces, RIM)
    return sea
