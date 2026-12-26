"""How a Reptilian or a Shadow lays its hands, sitting: both alike, the heel of each palm on its thigh, however long the fingers are, and the fingers
laid forward along it with a soft bend, on over the knee. (gp_seat.py's own way brings a hand down until its lowest point touches, which with such
fingers leaves the palm in the air over one fingertip.)

A rig takes part by rig["flat_hands"]; its lap pose is kit_hands' "lie_grey".
"""

import itertools
import json

import numpy as np

import gp_seat
import grey_seat

PALM_ON = 0.004                # metres a palm's lowest point lies over the thigh
THUMB_IN = -0.006              # ... and the root of the thumb, which is not bent out of the way, may lie in it, of those below
THUMB_CLEAR = ("GP_Shadow_01", "GP_Reptilian_02")     # whose thumbs' roots sank over a centimetre with the palm down: their palms rest a little higher
TILT, ROLL = 2, grey_seat.THUMB_ROLL      # degrees the hand points down along the thigh, and is rolled, its thumb's side up
CURLS = (-30.0, 18.0)          # degrees a finger may be straightened or bent
BACK_IN = 0.008                # metres the trunk may be in the backrest
FINGER_IN = -0.002             # metres a finger may lie in what is under it


def _gap(rig, gp, found, body, side, own):
    """Metres the lowest of the points `own` is over the thigh or lap straight under it (None: none of them is over it)."""
    rig[gp_seat.PROPERTY] = json.dumps(found)
    gp.reset(rig)
    gp.seated(rig, 0.0)
    points = body.points()[own]
    gap = points[:, 2] - gp_seat.top_under(points, body.triangles(f"thigh_{side}", f"calf_{side}", "pelvis"))
    gap = gap[np.isfinite(gap) & (gap > -grey_seat.DROOP * 2)]
    return float(gap.min()) if len(gap) else None


def _lay(rig, gp, found, arms, n):
    """Bring the palm of one hand, where found has it, onto its thigh; False where it is not over the thigh at all."""
    side = "lr"[n]
    palm = arms.body.of(f"hand_{side}")
    depth = gp_seat.THIGH_DEEP[bool(rig.get("skirted"))]
    thumb = arms.body.of(f"thumb_01_{side}")
    for _ in range(5):
        found["depth"][n] = depth
        gap = _gap(rig, gp, found, arms.body, side, palm)
        if gap is None:
            return False
        root = _gap(rig, gp, found, arms.body, side, thumb) if thumb.any() and rig.name.startswith(THUMB_CLEAR) else None
        if root is not None:
            gap = min(gap, root - THUMB_IN + PALM_ON)
        if abs(gap - PALM_ON) < 0.001:
            break
        depth -= (gap - PALM_ON) / rig.scale.x
        found["depth"][n] = depth
    return True


def _bad(rig, gp, found, arms):
    """How far into the belly or a leg the worse arm is, with both palms laid; None where one misses its thigh."""
    laid = [_lay(rig, gp, found, arms, 0), _lay(rig, gp, found, arms, 1)]        # both, though the first misses
    if not all(laid):
        return None
    rig[gp_seat.PROPERTY] = json.dumps(found)
    worst = 0.0
    for t in (0.0, *gp_seat.BREATHS):
        gp.reset(rig)
        gp.seated(rig, t)
        for side in "lr":
            into, leg = arms.depth(side)
            worst = max(worst, into, leg - gp_seat.LEG_DEEP + gp_seat.BELLY)
        points = arms.body.points()[arms.body.of("spine_02", "spine_01", "pelvis")]
        behind = points[(np.abs(points[:, 0]) < gp_seat.SEAT_HALF) & (points[:, 2] > 0.6) & (points[:, 2] < gp_seat.BACK_TOP), 1]
        if len(behind):
            worst = max(worst, float(behind.max()) + found["chair"] - gp_seat.BACKREST_FACE - BACK_IN + gp_seat.BELLY)
        if worst > gp_seat.BELLY:
            break
    return worst


def lap(rig, gp, found, arms):
    """The least lean and the most ordinary place, the same for both hands, with both palms on the thighs and the forearms clear (or the nearest)."""
    found["curl"] = [{}, {}]
    best = None
    places = [(on, apart, elbow) for elbow in gp_seat.ELBOWS for apart in gp_seat.APART if apart >= rig.get("palms_apart", 0.0) for on in (0.4, gp_seat.ON_THIGH, 0.65, 0.8)]
    for lean, place in itertools.product(gp_seat.LEANS, places):
        found["lean"] = lean
        found["arm"] = [[*place, TILT, ROLL], [*place, TILT, ROLL]]
        bad = _bad(rig, gp, found, arms)
        if bad is not None and (best is None or bad < best[0]):
            best = bad, lean, [list(a) for a in found["arm"]], list(found["depth"])
        if bad is not None and bad <= gp_seat.BELLY:
            break
    if best is None:
        raise ValueError(f"{rig.name}: no place where both palms are over the thighs")
    _, found["lean"], found["arm"], found["depth"] = best
    for n, side in enumerate("lr"):
        for digit in grey_seat.FINGERS:
            found["curl"][n][digit] = _bend(rig, gp, found, arms.body, n, side, digit)


def _bend(rig, gp, found, body, n, side, digit):
    """The further bend of one finger: as much of CURLS as leaves it on top of what is under it."""
    own = body.of(*[f"{digit}_0{k}_{side}" for k in (2, 3, 4)])
    if not own.any():                                      # a hand of three fingers has the bones of the fourth, and nothing on them
        return 0.0, 0.0

    def clear(bend):
        found["curl"][n][digit] = (bend, bend * 0.5)
        gap = _gap(rig, gp, found, body, side, own)
        return gap is None or gap >= FINGER_IN

    if digit != "thumb":
        bend = grey_seat._most(clear, CURLS)
    elif clear(0.0):                                       # a thumb is only straightened
        bend = 0.0
    else:
        bend = grey_seat._most(clear, (CURLS[0], 0.0))
    found["curl"][n][digit] = (bend, bend * 0.5)
    return bend, bend * 0.5
