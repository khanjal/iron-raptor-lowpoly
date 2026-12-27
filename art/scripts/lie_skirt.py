"""How a skirt lies on a sleeper: the shape key lie_body.LYING ("Lying"), worked out from the pose asleep (lie_sleep.py).

Standing, a skirt is a bell round the legs, and lying down it would stay one: a stiff hoop that one looks into from the foot of the bed. Cloth settles. Here
each ring of the skirt becomes the outline of cloth laid over two legs: the front on top of each, down between them and down beside them, the back flat on
the mattress, the two folded together at the sides. The hips keep the shape of the pressed seat, which goes over into this from ring to ring.

kit_people.skirt_rings says which point of which ring each vertex is. Everything is in metres; `lie_body` has the axes."""

import numpy as np

import lie_body
from lie_body import SIDES

COLUMNS = 14                    # points in a ring: 0 the front's middle on the left, 3 the left side, 6 and 7 the back's middle, 10 the right side
SETTLED = ((.76, 1.0), (.90, .4), (.95, 0.0))       # how much of this shape a ring has, by its height standing (drawn metres)
OFF = .017                      # from a leg's skin to the outside of the cloth on it
FLAT = -.005                    # the underside, over the mattress: a hair in it, as the calves are
FOLD = .006                     # the fold at each side
VALLEY = .030                   # the lowest the front comes between the legs
SPARE = .004                    # how much further out than it must the fold may be, where the skirt is wide
THIN = .6                       # how much of its thickness the cloth keeps where it is lain on
SHOULDER = .7                   # how far beside a leg's top the front begins to fall, in its radii
STEEP = np.radians(66)          # and how steeply at the most


APART = .06                     # legs this far apart have the front all the way down between them; it spans those that touch


def _drop(across, high, radius, low):
    """How low the front may come at `across` beside a leg's middle (all from that middle), clear of the leg."""
    return max(low, high - max(0.0, across - SHOULDER * radius) * np.tan(STEEP))


def _outline(leg, high, radius, wide, bed):
    """One side's half of a ring, from the front's middle to the back's: [(out from the middle line, height)]. leg, high: where the leg's middle is."""
    narrow = .03
    top, apart = high + radius, min(1.0, max(0.0, (leg - radius) / APART))
    first = max(leg - (.05 + (SHOULDER - .05) * apart) * radius, narrow + .015)
    near = leg + SHOULDER * radius + (top - bed - FOLD) / np.tan(STEEP)
    fold = min(max(wide, near), near + SPARE)
    between = (top - .010) * (1 - apart) + _drop(leg - narrow, top, radius, bed + VALLEY) * apart
    return np.array([(narrow, min(between, top - .004)), (first, top), (leg + SHOULDER * radius, top), (fold, bed + FOLD), (fold * .70, bed + FLAT),
                     (fold * .36, bed + FLAT), (narrow, bed + FLAT)])


def _outward(ring):
    """The way out of the outline at each of its points, as long as it takes there for cloth to be 1 thick on both sides of the corner."""
    edges = np.roll(ring, -1, axis=0) - ring
    edges /= np.maximum(np.linalg.norm(edges, axis=1), 1e-9)[:, None]
    way = edges + np.roll(edges, 1, axis=0)
    way = np.stack((way[:, 1], -way[:, 0]), axis=1)
    way /= np.maximum(np.linalg.norm(way, axis=1), 1e-9)[:, None]
    way /= np.clip(np.abs(way[:, 0] * edges[:, 1] - way[:, 1] * edges[:, 0]), .7, 1.0)[:, None]
    middle = ring.mean(axis=0)
    return way if ((ring - middle) * way).sum() > 0 else -way


def _ring(body, posed, row, bed):
    """(how far along the bed a ring lies, its outline as (y, height) by column, the way out at each)."""
    legs = []
    for side, sgn in SIDES:
        bone = body.number[f"{'thigh' if row['z'] > body.heads[body.number['calf_l'], 2] else 'calf'}_{side}"]
        legs.append(posed.heads[bone] + posed.turned[bone] @ (np.array((sgn * row["leg"][0], row["leg"][1], row["z"])) - body.heads[bone]))
    middle = (legs[0][1] + legs[1][1]) / 2
    under = bed + row.get("lift", 0.0)                                              # where its underside rests
    left, right = (_outline(abs(leg[1] - middle), leg[2], row["leg"][2] + OFF, row["wide"], under) for leg in legs)
    ring = np.concatenate((left * (-1, 1), right[::-1])) + (middle, 0.0)             # their left is toward -y
    return (legs[0][0] + legs[1][0]) / 2, ring, _outward(ring)


def _at(values, column):
    """The value of a ring at a column, which may lie between two."""
    low = int(np.floor(column))
    share = column - low
    return values[low % COLUMNS] * (1 - share) + values[(low + 1) % COLUMNS] * share


def settle(body, posed, bed):
    """Give a body with a skirt (body.skirt: rows, and per vertex its row, its column and how far it is off the outside) its lying shape: how far each
    point goes, at rest, from the pressed one."""
    rows, tags = body.skirt["rows"], body.skirt["tags"]
    rings = [_ring(body, posed, row, bed) for row in rows]
    heights, shares = zip(*SETTLED)
    numbers = np.array(sorted(tags))
    goals, share = np.zeros((len(numbers), 3)), np.zeros(len(numbers))
    for i, number in enumerate(numbers):
        row, column, out = tags[number]
        along, ring, way = rings[row]
        thick = out * (THIN if 3 < column < 10 else 1.0)
        goals[i] = (along, *(_at(ring, column) + _at(way, column) * thick))
        share[i] = np.interp(rows[row]["drawn"], heights, shares)
    turned = np.concatenate((posed.turned, np.eye(3)[None]))
    blended = np.einsum("nkij,nk->nij", turned[body.index[numbers]], body.weight[numbers])
    away = goals - body.skin(lie_body.Posed(posed.turned, posed.heads), numbers)
    body.settled = np.zeros_like(body.points)
    body.settled[numbers] = np.linalg.solve(blended, away[..., None])[..., 0] * share[:, None]
