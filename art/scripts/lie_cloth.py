"""How long hair and hanging cloth lie on a sleeper who has no skirt rings (the Nordics: nordic_body.py marks them on the mesh, gp_lie.py reads the marks).

Both go into the shape key lie_body.LYING as a skirt's rings do (lie_skirt.py): each marked point is taken from where it would be standing to where it
comes to rest. Cloth over the legs or trunk drapes onto them and falls beside them, cloth and hair behind the body lie flat on the mattress (the pillow
under the head and neck). Order in depth is kept, much squeezed, so that the two walls of a panel stay two.

The moves are found with a second shape, lie_body.DRAWN, for the part in which the knees are drawn up (`over_knees`, `close_to_back`). It is not on the
model: what the cloth does there is fitted to the finished move by lie_fit.py, which starts from the lying shape alone."""

import numpy as np

import lie_body
import lie_skirt

OVER = (.027, .000)     # metres from the skin to the cloth draped on it: on a leg, and on the trunk, where a hand lies on it
FLAT = (.055, .004)     # how far beside what it lies on cloth still keeps that height: beside a leg, beside the trunk
SAMPLES = 5             # points a side of each face of the body that cloth is laid on
FALL = 1.6              # how steeply cloth falls beside what it lies on (rise over run)
THIN = .12              # what is left of a point's distance from where it comes to rest, which keeps two walls apart
UNDER = .004            # how far under the lying surface the flattest of it goes
SPREAD = .005           # metres lower than that for what lies behind the body
PRESS = .012            # and under the pillow's top, for what the head lies on
LOCK = (.003, .004)     # how far over the skin the hair drawn forward lies on neck and chest, and how far beside them it keeps that height
HANG = .10              # metres over which such hair comes to lie on what is under it, from BESIDE over the head's joint down: a lock beside the face falls
BESIDE = .06            # to the pillow or along the neck
FALLS_FROM, FALLS_OVER = .15, .08        # metres over the head's joint where a bob's side starts to fall back, and over which it comes to lie flat
OUTWARD = .02           # metres further from the head's middle line that it then lies
KNEE = (.030, .055)     # how far over a raised leg's skin a coat's front is held, and how far beside it
MOST_LIFT = .16         # and the most it is raised
HUG, NARROW = .012, .12         # a cape held close: metres behind the back, and the most to either side
EDGE = (.24, .34)       # metres along the bed from the head's middle at which the pillow ends, softened


def _floor(points, head_x, on_pillow, bed, pillow, edge):
    """The height of the mattress, or for what belongs to the head the pillow, under each point; beyond the bed's side edge there is none."""
    near = np.clip((EDGE[1] - np.abs(points[:, 0] - head_x)) / (EDGE[1] - EDGE[0]), 0.0, 1.0)
    on_bed = bed - UNDER + np.where(on_pillow, (pillow - PRESS + UNDER) * near, 0.0)
    return np.where(points[:, 1] > edge, on_bed, -1.0)


def _draped(points, skin, reach, floor):
    """The height cloth comes to over each point: on the skin under it (reach: how far beside each of its points it keeps that height), or falling
    beside it, and never under the floor."""
    out = floor.copy()
    for start in range(0, len(points), 400):
        here = points[start:start + 400]
        away = np.hypot(here[:, 0, None] - skin[None, :, 0], here[:, 1, None] - skin[None, :, 1])
        out[start:start + 400] = np.maximum(floor[start:start + 400], (skin[None, :, 2] - FALL * np.maximum(away - reach, 0.0)).max(axis=1))
    return out


def _surface(body, standing, parts=(("thigh", "calf", "foot", "ball"), ("pelvis", "spine", "clavicle")), lie=None):
    """(points all over the faces of the body that hanging cloth lies on, how far beside each it keeps its height); the points are raised by the
    cloth's distance from the skin."""
    shares = np.array([(i, j, SAMPLES - i - j) for i in range(SAMPLES + 1) for j in range(SAMPLES + 1 - i)]) / SAMPLES
    skin = body.skin(standing)
    found, reach = [], []
    for bones, over, flat in (zip(parts, OVER, FLAT) if lie is None else ((part, *lie) for part in parts)):
        solid = ~body.loose & body.of(*bones)
        faces = body.faces[(body.mesh_faces == 0) & solid[body.faces].all(axis=1)]
        points = np.unique(np.einsum("sc,fcd->fsd", shares, skin[faces]).reshape(-1, 3).round(2), axis=0)
        found.append(points + (0.0, 0.0, over))
        reach.append(np.full(len(points), flat))
    return np.concatenate(found), np.concatenate(reach)


def shape(body, posed, bed, pillow, edge):
    """(how far each marked point goes, at rest, from the pressed one, to come to rest in a pose without any shape of its own; which of the points are
    cloth in front of the body, draped over it)."""
    numbers = np.flatnonzero(body.loose)
    standing = lie_body.Posed(posed.turned, posed.heads)
    turned = np.concatenate((posed.turned, np.eye(3)[None]))
    blended = np.einsum("nkij,nk->nij", turned[body.index[numbers]], body.weight[numbers])
    there = body.skin(standing, numbers)
    # where the point would be were it not pressed for sitting
    unpressed = there + np.einsum("nij,nj->ni", blended, body.upright[numbers] - body.points[numbers])
    head = body.of("Head", "neck")
    head_x = float(body.skin(standing, head & ~body.loose)[:, 0].mean())
    floor = _floor(unpressed, head_x, head[numbers], bed, pillow, edge)
    goal = unpressed.copy()
    hair = body.hair[numbers]
    # in front of the body at rest (-y) and not hair: draped over what it covers
    front = ~hair & (body.upright[numbers, 1] < body.middle_y(numbers))
    if front.any():
        rest = _draped(unpressed[front], *_surface(body, standing), np.maximum(floor[front], bed - UNDER))
        goal[front, 2] = rest + THIN * (unpressed[front, 2] - rest)
    # behind it: flat under it; hair: only what would be in the bed or the pillow is pressed out of it
    back = ~hair & ~front
    back &= floor > 0
    # spread a little way into the mattress, so that the hand beside the body lies on a cape and not under its top
    goal[back, 2] = floor[back] - SPREAD + THIN * np.maximum(unpressed[back, 2] - floor[back], -.1)
    low = hair & (unpressed[:, 2] < floor)
    goal[low, 2] = floor[low] + THIN * (unpressed[low, 2] - floor[low]) * .5
    # the locks, drawn forward: down onto the neck and chest, from under the head's joint on
    share = np.clip((body.heads[body.number["Head"], 2] + BESIDE - body.upright[numbers, 2]) / HANG, 0.0, 1.0)
    locks = hair & (body.upright[numbers, 1] < body.middle_y(numbers)) & (share > 0)
    # hair that all ends above the neck (a bob) has nothing to lie on in front: beside the face it falls back to the pillow, clear of cheek and mouth
    if hair.any() and body.upright[numbers[hair], 2].min() > body.heads[body.number["neck_01"], 2]:
        falls = np.clip((body.heads[body.number["Head"], 2] + FALLS_FROM - body.upright[numbers, 2]) / FALLS_OVER, 0.0, 1.0) * (hair & (body.upright[numbers, 1] < body.middle_y(numbers)))
        middle = float(body.skin(standing, head & ~body.loose)[:, 1].mean())
        goal[:, 2] += falls * (floor + THIN * (unpressed[:, 2] - floor) - goal[:, 2])
        goal[:, 1] += falls * OUTWARD * np.sign(unpressed[:, 1] - middle)
    elif locks.any():
        under = _draped(goal[locks], *_surface(body, standing, (("pelvis", "spine", "clavicle", "neck"),), LOCK), np.maximum(floor[locks], bed - UNDER))
        goal[locks, 2] += share[locks] * (under + THIN * (goal[locks, 2] - under) - goal[locks, 2])
    out = np.zeros_like(body.points)
    out[numbers] = np.linalg.solve(blended, (goal - there)[..., None])[..., 0]
    draped = np.zeros(len(body.points), dtype=bool)
    draped[numbers[front]] = True
    return out, draped


def over_knees(body, knees):
    """A gown's or coat's shape with the knees drawn up: the pressed one, its front raised wherever a thigh or shin would come through it. A lift and no
    more, so that no panel is torn or laid anew half way through a move."""
    numbers = np.array(sorted(body.skirt["tags"]))
    numbers = numbers[body.upright[numbers, 1] < body.middle_y(numbers)]
    turned = np.concatenate((knees.turned, np.eye(3)[None]))
    blended = np.einsum("nkij,nk->nij", turned[body.index[numbers]], body.weight[numbers])
    there = body.skin(lie_body.Posed(knees.turned, knees.heads), numbers)
    skin, reach = _surface(body, lie_body.Posed(knees.turned, knees.heads), (("thigh", "calf"),), KNEE)
    lift = np.clip(_draped(there, skin, reach, there[:, 2]) - there[:, 2], 0.0, MOST_LIFT)
    out = np.zeros_like(body.points)
    out[numbers] = np.linalg.solve(blended, (lift[:, None] * (0.0, 0.0, 1.0))[..., None])[..., 0]
    return out


def close_to_back(body):
    """A cape's shape while its wearer moves on a bed: drawn in close along the back and narrow, so that the arm that leans behind passes outside it.
    Worked out on the body at rest, so it follows the back however that bends."""
    numbers = np.flatnonzero(body.loose & ~body.hair)
    numbers = numbers[body.upright[numbers, 1] > body.middle_y(numbers)]
    goal = body.upright[numbers].copy()
    trunk = ~body.loose & (body.mesh == 0) & body.of("pelvis", "spine", "thigh")
    z, y = body.upright[trunk, 2], body.upright[trunk, 1]
    steps = np.arange(z.min(), z.max() + .05, .05)
    backs = [y[np.abs(z - at) < .06].max() if (np.abs(z - at) < .06).any() else float("nan") for at in steps]
    good = ~np.isnan(backs)
    back = np.interp(goal[:, 2], steps[good], np.asarray(backs)[good])
    goal[:, 1] = back + HUG + THIN * (goal[:, 1] - back)
    wide = np.abs(goal[:, 0])
    goal[:, 0] = np.sign(goal[:, 0]) * np.minimum(wide, NARROW + THIN * (wide - NARROW))
    out = np.zeros_like(body.points)
    out[numbers] = goal - body.points[numbers]
    return out


def settle(body, posed, bed, pillow, edge):
    """(how far each point of a skirt's rings (lie_skirt.py) and of the loose hair and cloth goes, at rest, from the pressed one; which are draped or
    ringed: those that follow the legs)."""
    out, draped = np.zeros_like(body.points), np.zeros(len(body.points), dtype=bool)
    if body.skirt:
        kept = body.settled
        lie_skirt.settle(body, posed, bed)
        out, body.settled = body.settled, kept
        draped[list(body.skirt["tags"])] = True
    if body.loose.any():
        others, over = shape(body, posed, bed, pillow, edge)
        out, draped = out + others, draped | over
    return out, draped
