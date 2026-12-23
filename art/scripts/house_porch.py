"""The front porch of a house (deck, steps, posts, beam, rail and its own low roof) and the flights of steps before a door.

Plan coordinates; the porch is on the front (-Y). Posts and rail stand on the deck, the beam and the roof go with the house's roof, so that the
cut views of the floors stay clear.

spec: {"x": (x0, x1) of the deck, "depth", "posts": [x of the posts' middles], "post": "square" or "tapered", "steps": (u, width) or None,
       "roof": "gable" or "shed", "over", "slope": rise to run of its roof, "beam": the beam's top over the deck,
       and where wanted "wall_posts": True for half a post on the house wall where each side rail ends, "open": True for boards on legs in place of a solid deck (its steps are then the caller's), "back": how far a gable roof runs back over the house}
"""

import big_parts as bp
import house_caps as hc
import house_parts as hp

OUT = 0.1
POST = 0.2                   # a square post
PIER = 0.44                  # the brick pier under a tapered post
PIER_H = 0.75                # its top over the deck
BEAM = 0.22
RAIL_H = 0.9
BAL = 0.04
NEWEL = 0.1
TREAD = 0.3
RISE = 0.18
ROOF_T = 0.1
STEPS = "steps"
K_DEPTH, K_POSTS, K_STONE, K_SLOPE = "depth", "posts", "stone", "slope"


def flight(root, loc, floor, colour, rail=None, width=1.6):
    """A landing level with the floor before a door and the treads down from it, one riser each. loc: a from the middle, b outwards from the
    base wall. rail: (colour) for posts and handrails at both sides."""
    n = max(1, round(floor / RISE))
    rise, half = floor / n, width / 2
    landing = 0.9
    loc.box(root, (-half, half), (-hp.SINK, landing), (-floor, 0.0), colour)
    for k in range(1, n):
        loc.box(root, (-half, half), (landing + TREAD * (k - 1), landing + TREAD * k), (-floor, -rise * k), colour)
    if rail is None:
        return
    foot = landing + TREAD * (n - 1) - 0.1
    for side in (-1, 1):
        a = side * (half - 0.05)
        ends = ((0.08, -0.002, 0.0), (landing - 0.05, -0.002, 0.0), (foot, -floor, -floor + rise))
        for b, z0, top in ends:
            loc.box(root, (a - 0.035, a + 0.035), (b - 0.035, b + 0.035), (top - 0.001 if top > z0 else z0, top + RAIL_H), rail)
        for (b0, _, t0), (b1, _, t1) in zip(ends, ends[1:]):
            section = [(b0, t0 + RAIL_H - 0.05), (b1, t1 + RAIL_H - 0.05), (b1, t1 + RAIL_H), (b0, t0 + RAIL_H)]
            hp.solid(root, [[loc.at(a + s, b, z) for b, z in section] for s in (-0.03, 0.03)], rail)


def posts_of(spec):
    """(x, y) of the porch's posts."""
    y = -OUT - spec[K_DEPTH] + 0.25
    return [(x, y) for x in spec[K_POSTS]]


def _post(root, x, y, floor, top, spec, colours):
    paint = colours["post"]
    if spec["post"] == "square":
        h = POST / 2
        root.box((x - h, x + h), (y - h, y + h), (floor - 0.002, top + 0.002), paint)
        for low in (floor, top - 0.1):
            root.box((x - h - 0.03, x + h + 0.03), (y - h - 0.03, y + h + 0.03), (low + 0.001, low + 0.099), paint)
        return
    p = PIER / 2
    pier_top = floor + PIER_H
    root.box((x - p, x + p), (y - p, y + p), (-0.02, pier_top), colours["plinth"])
    root.box((x - p - 0.04, x + p + 0.04), (y - p - 0.04, y + p + 0.04), (pier_top, pier_top + 0.07), colours[K_STONE])
    low, high = 0.16, 0.1
    rings = [[(x - h, y - h, z), (x + h, y - h, z), (x + h, y + h, z), (x - h, y + h, z)] for h, z in
             ((low, pier_top + 0.068), (high, top + 0.002))]
    hp.solid(root, rings, paint)
    root.box((x - 0.13, x + 0.13), (y - 0.13, y + 0.13), (top - 0.08, top + 0.001), paint)


def _rail(root, x0, x1, y, floor, axis, colour):
    """A rail along x (axis "x") from x0 to x1 at y, or along y: two rails and balusters."""
    def box(along, z, wide):
        a, b = along, (y - wide / 2, y + wide / 2)
        x, ys = (a, b) if axis == "x" else (b, a)
        root.box(x, ys, z, colour)

    if x1 - x0 < 0.15:
        return
    box((x0, x1), (floor + RAIL_H - 0.06, floor + RAIL_H), 0.07)
    box((x0, x1), (floor + 0.1, floor + 0.15), 0.05)
    n = max(1, int((x1 - x0) / 0.14))
    for k in range(1, n):
        u = x0 + (x1 - x0) * k / n
        box((u - BAL / 2, u + BAL / 2), (floor + 0.149, floor + RAIL_H - 0.059), BAL)


def _newel(root, x, y, floor, colour):
    h = NEWEL / 2
    root.box((x - h, x + h), (y - h, y + h), (floor - 0.002, floor + RAIL_H + 0.04), colour)
    root.box((x - h - 0.012, x + h + 0.012), (y - h - 0.012, y + h + 0.012), (floor + RAIL_H + 0.039, floor + RAIL_H + 0.065), colour)


def _wall_post(root, x, floor, colour):
    """Half a newel on the house wall, where a side rail ends."""
    h = NEWEL / 2
    root.box((x - h, x + h), (-OUT - 0.07, -OUT), (floor - 0.002, floor + RAIL_H + 0.04), colour)
    root.box((x - h - 0.012, x + h + 0.012), (-OUT - 0.082, -OUT), (floor + RAIL_H + 0.039, floor + RAIL_H + 0.065), colour)


def _deck(root, spec, floor, colours):
    x0, x1 = spec["x"]
    y0 = -OUT - spec[K_DEPTH]

    def paint(normal, _centre):
        return colours["deck"] if normal[2] > 0.5 else colours["plinth"]
    if spec.get("open"):
        _open_deck(root, (x0, x1), (y0, -OUT), floor, colours["deck"])
    else:
        root.box((x0, x1), (y0, -OUT - 0.035), (-0.02, floor - 0.001), paint)
    root.box((x0 - 0.03, x1 + 0.03), (y0 - 0.03, y0), (floor - 0.08, floor - 0.003), colours[K_STONE])


def _open_deck(root, x, y, floor, colour):
    """Boards up to the wall on square legs, open underneath."""
    under = floor - 0.14
    root.box(x, y, (under, floor - 0.001), colour)
    for a in (x[0] + 0.08, (x[0] + x[1]) / 2, x[1] - 0.08):
        for b in (y[0] + 0.08, y[1] - 0.08):
            root.box((a - 0.06, a + 0.06), (b - 0.06, b + 0.06), (-0.02, under + 0.002), colour)


def _step_posts(root, run, gap, at, colour):
    """A post at each end of a stretch of rail that stops at the steps: at = (y, the floor)."""
    for end, way in zip(run, (1, -1)):
        if min(abs(end - edge) for edge in gap) < 1e-6:
            _newel(root, end + way * NEWEL / 2, *at, colour)


def _rails(root, spec, floor, colour):
    y_front = -OUT - spec[K_DEPTH] + 0.25
    half_post = (POST if spec["post"] == "square" else PIER) / 2
    steps = spec[STEPS]
    gap = (steps[0] - steps[1] / 2, steps[0] + steps[1] / 2) if steps else (0.0, 0.0)
    marks = sorted(spec[K_POSTS])
    for a, b in zip(marks, marks[1:]):
        for u0, u1 in bp.stretches(a + half_post, b - half_post, [gap]):
            if u1 - u0 < 0.01:                                     # the steps start at the corner post itself
                continue
            _rail(root, u0, u1, y_front, floor, "x", colour)
            if steps:
                _step_posts(root, (u0, u1), gap, (y_front, floor), colour)
    for x in (marks[0], marks[-1]):
        _rail(root, y_front + half_post, -OUT - 0.03, x, floor, "y", colour)
        if spec.get("wall_posts"):
            _wall_post(root, x, floor, colour)


def deck_and_posts(root, spec, floor, colours):
    """What stands on the ground: the deck, its steps, the posts and the rail. Returns the height of the beam's underside."""
    _deck(root, spec, floor, colours)
    under = floor + spec["beam"] - BEAM
    for x, y in posts_of(spec):
        _post(root, x, y, floor, under, spec, colours)
    if spec.get("rail", True):
        _rails(root, spec, floor, colours["post"])
    if spec[STEPS] and not spec.get("open"):
        u, width = spec[STEPS]
        y0 = -OUT - spec[K_DEPTH]
        n = max(1, round(floor / RISE))
        rise = floor / n
        loc = bp.Local((u, y0), (1, 0), (0, -1), floor)
        for k in range(1, n):
            loc.box(root, (-width / 2, width / 2), (TREAD * (k - 1) - 0.001, TREAD * k), (-floor - 0.02, -rise * k), colours[K_STONE])
    return under


def _beam(body, spec, under, colour):
    marks = sorted(spec[K_POSTS])
    y = -OUT - spec[K_DEPTH] + 0.25
    a, b = marks[0] - 0.14, marks[-1] + 0.14          # past the posts' caps, not in one plane with their ends
    body.box((a, b), (y - 0.12, y + 0.12), (under, under + BEAM), colour)
    for x in (marks[0], marks[-1]):
        body.box((x - 0.11, x + 0.11), (y + 0.12, -OUT), (under + 0.001, under + BEAM - 0.001), colour)


def roof(body, spec, floor, colours):
    """The beam on the posts and the porch's roof."""
    under = floor + spec["beam"] - BEAM
    _beam(body, spec, under, colours["trim"])
    (_gable_roof if spec["roof"] == "gable" else _shed_roof)(body, spec, under + BEAM, colours)


def _gable_roof(body, spec, z, colours):
    x0, x1 = spec["x"]
    over, slope = spec["over"], spec[K_SLOPE]
    mid, half = (x0 + x1) / 2, (x1 - x0) / 2
    front = -OUT - spec[K_DEPTH] - over
    top = z + slope * half
    a, b = x0 - over, x1 + over
    low = z - slope * over
    back = spec.get("back", 0.0)
    for edge in (a, b):
        outline = [(edge, low), (mid, top), (mid, top + ROOF_T), (edge, low + ROOF_T)]
        hp.prism_y(body, outline, (front, back), lambda n: colours["roof"] if n[2] > 0.3 else colours["trim"])
        hc.courses_on(body, ((edge, front + 0.03, low + ROOF_T), (edge, back - 0.02, low + ROOF_T)),
                      ((mid, front + 0.03, top + ROOF_T), (mid, back - 0.02, top + ROOF_T)), colours["roof"], 0.4)
        rake = [(edge, low - 0.03), (mid, top - 0.03), (mid, top + ROOF_T + 0.02), (edge, low + ROOF_T + 0.02)]
        hp.prism_y(body, rake, (front - 0.035, front + 0.005), colours["trim"])
    hc.bar(body, (mid, front, top + ROOF_T + 0.01), (mid, back - 0.02, top + ROOF_T + 0.01), colours["roof"], 0.08)
    wall_y = -OUT - spec[K_DEPTH] + 0.14
    hp.prism_y(body, [(x0 + 0.02, z - 0.005), (x1 - 0.02, z - 0.005), (mid, top)], (wall_y, wall_y + 0.1), colours["wall"])


def _shed_roof(body, spec, z, colours):
    """A low roof against the house, hipped at its outer corners."""
    x0, x1 = spec["x"]
    over, slope = spec["over"], spec[K_SLOPE]
    a, b, front, back = x0 - over, x1 + over, -OUT - spec[K_DEPTH] - over, -OUT + 0.02
    run = back - front
    thick = 0.14
    eave = z + thick - slope * over
    high = eave + slope * run
    corners = [(a, front), (b, front), (b, back), (a, back)]
    bottom = [body._verts([(x, y, eave - thick)]) for x, y in corners]
    top = [body._verts([(x, y, eave)]) for x, y in corners]
    r0 = body._verts([(a + run, back, high)])
    r1 = body._verts([(b - run, back, high)])
    trim, paint = colours["trim"], colours["roof"]
    body._face(bottom[::-1], trim)
    for k in range(4):
        m = (k + 1) % 4
        body._face((bottom[k], bottom[m], top[m], top[k]), trim)
    e0, e1, e2, e3 = top
    body._face((e0, e1, r1, r0), paint)
    body._face((e1, e2, r1), paint)
    body._face((e3, e0, r0), paint)
    body._face((e2, e3, r0, r1), paint)
    hc.courses_on(body, ((a, front, eave), (b, front, eave)), ((a + run, back, high), (b - run, back, high)), paint, 0.4)
    hc.courses_on(body, ((b, front, eave), (b, back, eave)), ((b - run, back, high), (b - run, back, high)), paint, 0.4)
    hc.courses_on(body, ((a, back, eave), (a, front, eave)), ((a + run, back, high), (a + run, back, high)), paint, 0.4)
    for x, r in ((a, a + run), (b, b - run)):
        hc.bar(body, (x, front, eave + 0.01), (r, back, high + 0.01), paint)
