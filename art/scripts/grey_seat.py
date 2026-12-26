"""How a Grey sits, beside what gp_seat.py does for everybody: long hands laid flat on the lap, each finger bent until it rests on what is under it,
and the sides of the elder's robe kept from folding inward at the hips.

A rig takes part by its marks (fresh_people.seat_grey, grey_cast.draw): "long_hands" with "lap_places", and "robe".
"""

import json

import numpy as np

import gp_seat

FINGERS = ("thumb", "index", "middle", "ring", "pinky")
HIP_ROW, HIP_SIDE = 0.02, 0.05         # metres: how far from the hips' height, and at least how far out from the middle, a robe's row there is
HIP_HELD = (0.03, 0.07)                # metres forward and up it is held
UNFOLDED = ("pelvis", "spine", "thigh", "calf")                       # what leads the cloth whose sides are unfolded
UNFOLD_GRID, UNFOLD_WALLS = 0.004, 0.016                             # metres between the rays; how near the other wall's corner is
ARM_LED = ("lowerarm", "hand", *FINGERS)                             # arms and hands: not cloth the rays look for
UNFOLD_STEPS = (0.04, 0.02, 0.01, 0.005)                             # metres a corner is moved at a time
UNFOLD_WAYS = np.array([(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if x or y or z], float)
PALM_ON = 0.004                        # metres a palm's lowest point lies over what is straight below it
CURLS = (-35.0, 25.0)                  # degrees a finger may be straightened or bent to come down on what is under it
BEYOND_KNUCKLE = (0.0, 70.0)           # and degrees its end may be bent further, past the knuckle's segment
FINGER_ON = 0.0025                     # metres a finger's lowest point lies over it
ROOT_DEEP = -0.001                     # metres its root may be in it
PAST_WRIST = 0.012                     # metres past the wrist joint from which a point is hand, not the joint that meets the arm
THUMB_ROLL = 9.0                       # degrees the hand is rolled, its thumb's side up: the thumb's root is thicker than the palm
SWAY = (0.0, *gp_seat.BREATHS, 0.25, 0.75)        # places in the Sit loop looked at for a finger's clearance


def _through(start, way, triangles):
    """Which of the segments from `start` along `way` go through one of the triangles (Moller-Trumbore, all against all)."""
    one, two = triangles[:, 1] - triangles[:, 0], triangles[:, 2] - triangles[:, 0]
    cross = np.cross(way[:, None, :], two[None, :, :])
    det = (one[None] * cross).sum(axis=2)
    with np.errstate(divide="ignore", invalid="ignore"):
        rel = start[:, None, :] - triangles[None, :, 0]
        u = (rel * cross).sum(axis=2) / det
        other = np.cross(rel, one[None])
        v = (way[:, None, :] * other).sum(axis=2) / det
        t = (two[None] * other).sum(axis=2) / det
    return ((np.abs(det) > 1e-14) & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0) & (t < 1)).any(axis=1)


def crossings(rig, body, side):
    """How many edges of one hand, past the wrist joint, go through the cloth, the body or the cuff (what tests/test_grey_hands.py looks for)."""
    skin = body.skin
    lead = np.array([skin.names[i] if i < len(skin.names) else "" for i in skin.dominant])
    mine = np.array([n.startswith((*FINGERS, "hand")) and n.endswith(f"_{side}") for n in lead])
    wrist, elbow = (np.array(rig.data.bones[f"{n}_{side}"].head_local) for n in ("hand", "lowerarm"))
    along = (body.rest[:, :3] - wrist) @ ((wrist - elbow) / np.linalg.norm(wrist - elbow)) * rig.scale.x
    faces = body.faces
    hand = faces[mine[faces].all(axis=1)]
    edges = np.unique(np.sort(np.concatenate([hand[:, [0, 1]], hand[:, [1, 2]], hand[:, [2, 0]]]), axis=1), axis=0)
    edges = edges[(along[edges] > PAST_WRIST).all(axis=1)]
    own = (lead[faces[:, 0]] == f"lowerarm_{side}") & (along[faces].max(axis=1) > -0.02)
    others = faces[~mine[faces].any(axis=1) & ~own]
    world = skin.world()
    start, way = world[edges[:, 0]], world[edges[:, 1]] - world[edges[:, 0]]
    ends = np.concatenate([start, start + way])
    tris = world[others]
    near = ((tris.max(axis=1) >= ends.min(axis=0)) & (tris.min(axis=1) <= ends.max(axis=0))).all(axis=1)
    return int(_through(start, way, tris[near]).sum()) if near.any() else 0


def _led_by(skin, *starts):
    """Which vertices are led by a bone whose name starts so."""
    return np.array([(skin.names[i] if i < len(skin.names) else "").startswith(starts) for i in skin.dominant])


def unfold_robe(rig, body, seated, move):
    """`move` (metres, one a vertex; seated: the places it starts from) with a robe's sides kept outside sitting: its row level with the hips, which would
    swing back and down with the thighs, is held up and forward, and then no side is left folded in."""
    row = (_led_by(body.skin, "thigh") & (np.abs(body.rest[:, 2] - rig.data.bones["thigh_l"].head_local.z) * rig.scale.x < HIP_ROW)
           & (np.abs(body.rest[:, 0]) * rig.scale.x > HIP_SIDE))
    held = seated + move + row[:, None] * np.array((0.0, -HIP_HELD[0], HIP_HELD[1]))
    return _unfold(rig, body, held) - seated


def _backs(points, faces, grid, side):
    """(how many of the grid's level rays from one side meet the back of a face first, the faces they meet). grid: (ahead, up), world metres."""
    a, b, c = (points[faces[:, k]] for k in range(3))
    ab, ac = b - a, c - a
    det = ab[:, 2] * -ac[:, 1] - ac[:, 2] * -ab[:, 1]                          # its sign: which way the face looks along x
    keep = np.abs(det) > 1e-12
    a, ab, ac, det = a[keep], ab[keep], ac[keep], det[keep]
    ahead, up = grid[:, 0, None] + a[:, 1], grid[:, 1, None] - a[:, 2]
    u = (up * -ac[:, 1] - ac[:, 2] * ahead) / det
    v = (ab[:, 2] * ahead - up * -ab[:, 1]) / det
    near = np.where((u >= 0) & (v >= 0) & (u + v <= 1), side * (a[:, 0] + u * ab[:, 0] + v * ac[:, 0]), -np.inf)
    first = near.argmax(axis=1)
    back = np.isfinite(near.max(axis=1)) & (det[first] * side <= 0)
    return int(back.sum()), np.flatnonzero(keep)[np.unique(first[back])]


def _unfold(rig, body, points):
    """The seated places (world metres) with no side of a tunic seen from within, from the hips to behind the knee: a corner of a face that shows its
    back, with the cloth of the other wall beside it, is moved a little at a time to wherever fewer rays meet a back, until none does."""
    hip = rig.matrix_world @ rig.pose.bones["pelvis"].head
    grid = np.array([(-hip.y + ahead * UNFOLD_GRID, hip.z + up * UNFOLD_GRID) for ahead in range(-15, 63) for up in range(-27, 28)])
    faces = np.asarray(body.faces)
    height = points[faces][:, :, 2]
    arm = _led_by(body.skin, *ARM_LED)
    faces = faces[(height.max(axis=1) > hip.z - 0.14) & (height.min(axis=1) < hip.z + 0.15) & ~arm[faces].all(axis=1)]
    led = _led_by(body.skin, *UNFOLDED)
    together = np.linalg.norm(body.rest[:, None] - body.rest[led][None], axis=2).T * rig.scale.x < UNFOLD_WALLS
    index = np.flatnonzero(led)

    def seen(at):
        found = [_backs(at, faces, grid, side) for side in (-1, 1)]
        return sum(count for count, _ in found), np.concatenate([which for _, which in found])

    out = points.copy()
    count, which = seen(out)
    for step in UNFOLD_STEPS:
        better = True
        while count and better:
            better = False
            for corner in [v for v in np.unique(faces[which]) if led[v]]:
                found = _nudged(seen, out, np.flatnonzero(together[np.searchsorted(index, corner)]), step, count)
                if found:
                    out, count, which, better = *found, True
    return out


def _nudged(seen, points, group, step, count):
    """(places, rays meeting a back, their faces) with the corners `group` moved a step the first way that leaves fewer than `count`; None if none."""
    for move in UNFOLD_WAYS * step:
        tried = points.copy()
        tried[group] += move
        now, faced = seen(tried)
        if now < count:
            return tried, now, faced
    return None


def lap_hands(rig, gp, found, arms):
    """Long hands lie where the rig says (rig["lap_places"]: the lean, then (along the thigh, apart, elbow, tilt) for each hand), each moved up or down
    until its palm rests on the thigh or the cloth over it."""
    found["lean"], places = json.loads(rig["lap_places"])
    for n, side in enumerate("lr"):
        found["arm"][n] = [*places[n], THUMB_ROLL]
        depth = gp_seat.THIGH_DEEP[bool(rig.get("skirted"))]
        for _ in range(4):
            found["depth"][n] = depth
            depth -= (_palm_gap(rig, gp, found, arms.body, side) - PALM_ON) / rig.scale.x
        found["depth"][n] = depth
    found["curl"] = [{}, {}]
    for n, side in enumerate("lr"):
        for digit in FINGERS:
            found["curl"][n][digit] = _curl(rig, gp, found, arms.body, (n, side, digit))


def _curl(rig, gp, found, body, which):
    """(degrees added to the lap pose along one finger, further degrees beyond its knuckle's segment): as far down as all of it goes with FINGER_ON left
    over the thigh, lap or other hand under it, and then its end further, where it was the knuckle that stopped it."""
    n, side, digit = which
    mine = [name.startswith(digit) and name.endswith(f"_{side}") for name in body.lead]
    root = np.array([own and name.startswith(f"{digit}_01") for own, name in zip(mine, body.lead)])
    rest = np.array(mine) & ~root
    end = rest & np.array([not name.startswith(f"{digit}_02") for name in body.lead])

    def gap(bend, own):
        """The least of the points `own` over what is straight under or over them (infinite: nothing there), the finger bent so."""
        found["curl"][n][digit] = bend
        rig[gp_seat.PROPERTY] = json.dumps(found)
        least = np.inf
        for t in SWAY:
            gp.reset(rig)
            gp.seated(rig, t)
            points = body.points()[own]
            over = points[:, 2] - gp_seat.top_under(points, body.triangles(f"thigh_{side}", f"calf_{side}", "pelvis"))
            least = float(min([least, *over[np.isfinite(over)]]))
        return least

    deepest = min(ROOT_DEEP, gap((0.0, 0.0), root))                   # the root is the palm's: no deeper for the bend than it is without
    def best(base):
        return base, _most(lambda more: gap((base, more), end) >= FINGER_ON, BEYOND_KNUCKLE)

    if digit != "thumb":
        return best(_most(lambda bend: gap((bend, 0.0), rest) >= FINGER_ON and gap((bend, 0.0), root) >= deepest, CURLS))
    tip = np.array(mine) & np.array([name.startswith((f"{digit}_03", f"{digit}_04")) for name in body.lead])

    def cost(bends):                              # a thumb: every bend of its root is tried, for the one whose end lies nearest without anything in
        height = gap(bends, tip)
        inside = max(0.0, FINGER_ON - gap(bends, rest)) + max(0.0, deepest - gap(bends, root))
        through = 0
        for t in SWAY:                            # (the pose gap() left has the bends on)
            gp.reset(rig)
            gp.seated(rig, t)
            through += crossings(rig, body, side)
        return through, 20.0 * inside + min(height, 0.05), abs(bends[0])

    return min((best(float(base)) for base in range(-45, 26, 5)), key=cost)


def _most(clear, between):
    """The most of the range for which clear() holds, to half a degree (its least where nothing does)."""
    low, high = between
    if clear(high):
        return high
    for _ in range(7):
        middle = (low + high) / 2
        low, high = (middle, high) if clear(middle) else (low, middle)
    return round(low, 2)


def _palm_gap(rig, gp, found, body, side):
    """Metres the lowest point of a sitting palm is over the thigh or lap straight below it; less where its thumb's root, which bulges under it,
    would be in the lap (so that PALM_ON keeps that out too)."""
    rig[gp_seat.PROPERTY] = json.dumps(found)
    gp.reset(rig)
    gp.seated(rig, 0.0)
    palm = body.points()[body.of(f"hand_{side}")]
    gap = palm[:, 2] - gp_seat.top_under(palm, body.triangles(f"thigh_{side}", f"calf_{side}", "pelvis"))
    gap = gap[np.isfinite(gap)]
    if not len(gap):
        raise ValueError(f"{rig.name}: hand_{side} is not over the lap")
    root = body.points()[body.of(f"thumb_01_{side}")]
    under = root[:, 2] - gp_seat.top_under(root, body.triangles(f"thigh_{side}", f"calf_{side}", "pelvis"))
    under = under[np.isfinite(under)]
    return float(min(gap.min(), under.min() + PALM_ON if len(under) else np.inf))
