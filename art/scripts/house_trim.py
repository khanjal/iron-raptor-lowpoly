"""The woodwork inside a house: casings round the windows and outside doors, baseboards along the walls and the newel posts of a stair.

Plan coordinates. A wall here is (axis, line, half its thickness, u0, u1): axis "x" runs along x on the line y = `line`.
"""

import big_parts as bp

CASE, CASE_T = 0.07, 0.015          # a casing's width, and how far it stands off the wall
BASE_H, BASE_T = 0.10, 0.012
NEWEL, CAP = 0.09, 0.012
RAIL_IN = 0.0675                    # from a flight's well side to the middle of its guard and handrail
EPS = 1e-6


def casing(body, head, loc, face, size, colour, sill=True):
    """Boards round an opening of size = (width, height) on the room's face of a wall. loc: a along it, b = `face` that face (b grows outwards),
    z from the opening's foot. The head board goes into `head`, which is another node's soup for a window that reaches the cut."""
    width, height = size
    b = (face - CASE_T, face)
    if sill and head is body:                  # one closed frame costs a third less than four boards
        loc.ring(body, (-CASE, width + CASE, -CASE, height + CASE), (0.0, width, 0.0, height), b, colour)
        return
    for a in ((-CASE, 0.0), (width, width + CASE)):
        loc.box(body, a, b, (0.0, height), colour)
    loc.box(head, (-CASE, width + CASE), b, (height, height + CASE), colour)
    if sill:
        loc.box(body, (-CASE, width + CASE), b, (-CASE, 0.0), colour)


def _board(soup, axis, along, across, z, colour):
    x, y = (along, across) if axis == "x" else (across, along)
    soup.box(x, y, (z, z + BASE_H), colour)


def _corner(walls, axis, at, line, way):
    """How far a room's side on the line `line` stops short of its end at `at`: the half thickness of a wall standing across there on the room's
    own side of the line (`way`), else 0: past a wall that ends on the line from the other side the boards of two open rooms meet."""
    across = "y" if axis == "x" else "x"
    return next((half for a, l, half, u0, u1 in walls if a == across and abs(l - at) < EPS and u0 - 0.2 <= line + way * 0.25 <= u1 + 0.2), 0.0)


def _kept(keep_out, axis, face):
    """The stretches of the rects of keep_out that a board on the line `face` would run through."""
    turned = [(x, y) if axis == "x" else (y, x) for x, y in keep_out]
    return [along for along, across in turned if across[0] < face < across[1]]


def _side(walls, gaps, keep_out, axis, line, way, ends):
    """[(wall face, u0, u1)] of the boards on one side of a room, `way` pointing into it from the wall."""
    lap = BASE_T if axis == "y" else 0.0                      # boards along x run into the corners; those along y stop at their faces
    lo, hi = (end + turn * (half + lap) if half else end for end, turn, half in
              ((ends[0], 1, _corner(walls, axis, ends[0], line, way)), (ends[1], -1, _corner(walls, axis, ends[1], line, way))))
    for a, l, half, u0, u1 in walls:
        if a != axis or abs(l - line) > EPS:
            continue
        face = line + way * half
        out = list(gaps.get((axis, line), [])) + _kept(keep_out, axis, face + way * EPS)
        for s0, s1 in bp.stretches(max(lo, u0), min(hi, u1), out):
            if s1 - s0 > 0.02:
                yield face, s0, s1


def baseboards(soup, walls, rooms, gaps, keep_out, z, colour):
    """Boards at the foot of every wall of `rooms` [(x0, x1, y0, y1)], broken at gaps = {(axis, line): [(u0, u1)]} (the doors) and at the rects
    keep_out [((x0, x1), (y0, y1))] (the stair, the chimney)."""
    for x0, x1, y0, y1 in rooms:
        for axis, line, way, ends in (("x", y0, 1, (x0, x1)), ("x", y1, -1, (x0, x1)), ("y", x0, 1, (y0, y1)), ("y", x1, -1, (y0, y1))):
            for face, u0, u1 in _side(walls, gaps, keep_out, axis, line, way, ends):
                _board(soup, axis, (u0, u1), tuple(sorted((face, face + way * BASE_T))), z, colour)


def alcove_boards(soup, x, inner, front, back, z, colour):
    """Boards in a dormer's bay: the front wall's face at y = front, the sides at x +- inner, back to y = back."""
    _board(soup, "x", (x - inner, x + inner), (front, front + BASE_T), z, colour)
    for side in (-1, 1):
        _board(soup, "y", (front + BASE_T, back), tuple(sorted((x + side * inner, x + side * (inner - BASE_T)))), z, colour)


def _newel(soup, x, y, z, colour):
    """A square post from z = (floor, top) with a cap."""
    half = NEWEL / 2
    soup.box((x - half, x + half), (y - half, y + half), z, colour)
    soup.box((x - half - CAP, x + half + CAP), (y - half - CAP, y + half + CAP), (z[1], z[1] + 0.025), colour)


def newels(here, above, u0, u1, first, z, width, risers, step, colour):
    """A post at both ends of both flights' well rails, in the stair's own axes: here and above as for big_parts.stair."""
    riser, tread = step
    back, half = first + bp.run_of(risers, tread), z + risers * riser
    tall = bp.GUARD_H + 0.04
    for soup, x, ends in ((here, u0 + width - RAIL_IN, ((first, z, z + riser), (back, half, half))),
                          (above, u1 - width + RAIL_IN, ((back, half, half + riser), (first, half + risers * riser, half + risers * riser)))):
        for y, floor, nose in ends:
            _newel(soup, x, y, (floor, nose + tall), colour)
