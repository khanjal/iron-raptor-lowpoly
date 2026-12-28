"""How the fox sits and how it lies curled up asleep, as plain numbers (numpy only; cat_body.py's body): the two ends of its LieDown. The third, standing, is
Idle's first key. The way between is worked out by cat_rest_moves.py from the plan in fox_rest_plans.py, as for the cats, and clips_cat_rest.py keys it.

It sits like a small dog, upright on its rump with all four paws flat and the brush laid round the left ones. It sleeps in a ball on its right hip: the hind
legs folded into the hollow of the body, the forepaws in front of them, the brush round the outside with its white tip against the nose.
"""

import math

import numpy as np

import cat_body as cb
from cat_body import CHAINS, FRONT, HIND, NECK, TAIL, TRUNK, UP
from cat_rest_moves import FLOOR
from fox_rest_plans import CURL, LIE, SIT

LEVEL = np.array((1.0, 1.0, 0.0))
LOWEST, HIGHEST, HALVINGS = -80.0, 60.0, 18                      # degrees and steps of the search for a tail bone's way down to the floor
ON_HEAD = ("Ear_L", "Ear_R", "eyelid_l", "eyelid_r")


def _side(foot):
    """The sign of a leg's side and of the numbers its table gives: the left is +X."""
    return np.array((1.0 if foot[0] == "L" else -1.0, 1.0, 1.0))


def _low(pose, *bones):
    return float(pose.points(pose.body.held_by(*bones))[:, 2].min())


def _shift(pose, name, by):
    pose.shifts[pose.body.number[name]] = by


def _blank(stand):
    """The body with every joint where the skeleton has it."""
    out = stand.copy()
    out.shifts[:] = 0.0
    return out


def _with_head(pose):
    """Ears and lids as the head is turned."""
    for name in ON_HEAD:
        pose.set(name, pose.turn("Head"))
    pose.place()


# ===== legs and brush =============================================================================================

def hind_leg(pose, foot, at, turn, knee):
    """A hind leg with its hock at `at`, the paw turned `turn` and the knee towards `knee` (armature axes)."""
    body, (upper, lower, paw) = pose.body, CHAINS[foot]
    hip = pose.at(upper).copy()
    thigh, shank = (body.offset[body.number[name]] + pose.shifts[body.number[name]] for name in (lower, paw))
    a, b = float(np.linalg.norm(thigh)), float(np.linalg.norm(shank))
    way = cb.unit(at - hip)
    far = min(max(float(np.linalg.norm(at - hip)), abs(a - b) * 1.001), (a + b) * 0.9995)
    along = (a * a - b * b + far * far) / (2.0 * far)
    side = cb.across(way, knee)
    bend = hip + way * along + side * math.sqrt(max(0.0, a * a - along * along))
    flat = np.cross(body.head(paw) - body.head(upper), body.head(lower) - body.head(upper))
    now = np.cross(way, side)
    for name, rest, line in ((upper, thigh, bend - hip), (lower, shank, hip + way * far - bend)):
        pose.set(name, cb.frame(line, now) @ cb.frame(rest, flat).T)
    pose.set(paw, turn)
    pose.place()


def foreleg(pose, foot, at, flat, shin, arm):
    """A foreleg with the joint of its paw at `at`: the paw turned `flat`, the short bone over it `shin`, the long one `arm`, its top wherever that takes it."""
    body, (upper, lower, paw) = pose.body, CHAINS[foot]
    wrist = at - shin @ body.offset[body.number[paw]]
    pose.set(upper, arm)
    pose.put(upper, wrist - arm @ body.offset[body.number[lower]])
    _shift(pose, lower, 0.0)
    _shift(pose, paw, 0.0)
    pose.set(lower, shin)
    pose.set(paw, flat)
    pose.place()


def _tail_line(body, n):
    """Which way a tail bone goes at rest: to the next one, the last to its farthest points."""
    if n < 2:
        return cb.unit(body.head(TAIL[n + 1]) - body.head(TAIL[n]))
    away = body.co[body.held_by(TAIL[2])] - body.head(TAIL[2])
    far = np.linalg.norm(away, axis=1)
    return cb.unit(away[far > far.max() * 0.8].mean(axis=0))


def _aim_tail(pose, headings, up, rolls):
    """The tail's bones along these ways, each bent the least from the one before and turned `rolls` about its own length."""
    above = pose.turn("Hips")
    for n, name in enumerate(TAIL):
        way = cb.way(headings[n], up[n])
        above = cb.swing(above @ _tail_line(pose.body, n), way) @ above
        pose.set(name, cb.about(way, math.radians(rolls[n])) @ above)
    pose.place()


def lay_tail(pose, ways, rolls=(0.0, 0.0, 0.0)):
    """The tail along ways of (heading, elevation); None: as low as the floor lets that bone and what hangs from it go."""
    headings, up = [heading for heading, _ in ways], [elevation or 0.0 for _, elevation in ways]
    for n in (n for n, (_, elevation) in enumerate(ways) if elevation is None):
        low, high = LOWEST, HIGHEST
        for _ in range(HALVINGS):
            up[n] = (low + high) / 2.0
            _aim_tail(pose, headings, up, rolls)
            low, high = (low, up[n]) if _low(pose, *TAIL[n:]) > FLOOR else (up[n], high)
        up[n] = high
    _aim_tail(pose, headings, up, rolls)


# ===== the two poses ==============================================================================================

def sit(stand, table=None):
    """Sitting, its forepaws where they stand."""
    p, body, out = table or SIT, stand.body, _blank(stand)
    leg, level = body.leg, np.eye(3)
    for name in TRUNK + NECK:
        out.set(name, cb.turned(0.0, p["pitch"][name], 0.0))
    for name in ("Spine", "Chest"):
        _shift(out, name, body.offset[body.number[name]] * (p["short"] - 1.0))
    _with_head(out)
    out = out.moved(UP * (FLOOR - _low(out, "Hips")))
    for foot in FRONT:
        upper, lower, paw = CHAINS[foot]
        reach = body.offset[body.number[lower]] + body.offset[body.number[paw]]
        at = np.array((_side(foot)[0] * p["fore"][0] * leg, out.at(upper)[1] + p["fore"][1] * leg + reach[1], body.low(foot, level) + FLOOR))
        foreleg(out, foot, at, level, level, level)
    ahead = float(out.at(CHAINS["LF"][2])[1])
    for foot in HIND:
        upper = CHAINS[foot][0]
        out.put(upper, out.at(upper) + np.array(p["haunch"]) * leg * _side(foot))
        at = np.array((_side(foot)[0] * p["hind"][0] * leg, ahead + p["hind"][1] * leg, body.low(foot, level) + FLOOR))
        hind_leg(out, foot, at, level, np.array(p["knee"]) * _side(foot))
    lay_tail(out, p["tail"])
    return out.moved(np.array((0.0, float(stand.at(CHAINS["LF"][2])[1]) - ahead, 0.0)))


def _curl_trunk(out, p):
    """Trunk, neck and head as the table turns them, each part of the trunk let down on the floor."""
    body = out.body
    for name in TRUNK + NECK:
        out.set(name, cb.turned(*p["turns"][name]))
    for name, share in zip(NECK, p["short"]):
        _shift(out, name, body.offset[body.number[name]] * (share - 1.0))
    for name in ("Spine", "Chest"):
        _shift(out, name, np.array(p["joints"][name]) * body.leg)
    _with_head(out)
    out = out.moved(UP * (FLOOR - _low(out, "Hips")))
    for name, skin in (("Spine", ("Spine",)), ("Chest", ("Chest", "Neck1"))):
        out.put(name, out.at(name) + UP * (FLOOR - _low(out, *skin)))
    out.put("Head", out.at("Head") + UP * (p["chin"] * body.leg - _low(out, "Head")))
    return out


def curl(stand, table=None):
    """Asleep in a ball, the hips over where they stand."""
    p, body = table or CURL, stand.body
    out, leg = _curl_trunk(_blank(stand), p), body.leg
    under = out.at("Hips") * LEVEL
    for foot in HIND:
        q, upper = p[foot], CHAINS[foot][0]
        turn = cb.turned(*q["turn"])
        out.put(upper, out.at(upper) + np.array(q["haunch"]) * leg)
        at = under + np.array(q["at"]) * leg + UP * (body.low(foot, turn) + FLOOR)
        hind_leg(out, foot, at, turn, out.turn("Hips") @ (np.array(q["knee"]) * _side(foot)))
    for foot in FRONT:
        x, y, heading, along, rise, bend, roll = p[foot]
        flat, line = cb.about(UP, math.radians(heading)), cb.way(along, rise)
        at = under + np.array((x, y, 0.0)) * leg + UP * (body.low(foot, flat) + FLOOR)
        arm = cb.about(line, math.radians(roll)) @ cb.swing(flat @ body.offset[body.number[CHAINS[foot][1]]], line) @ flat
        foreleg(out, foot, at, flat, cb.part_way(flat, arm, bend), arm)
    lay_tail(out, p["tail"], p["rolls"])
    return out


def ends(stand):
    """{"sit", "sleep", "stand"}: the sleeping one lies where the plan has it, from where the fox sat."""
    sat, asleep = sit(stand), curl(stand)
    by = (sat.at("Hips") - asleep.at("Hips")) * LEVEL + np.array((*LIE, 0.0)) * stand.body.leg
    return {"sit": sat, "sleep": asleep.moved(by), "stand": stand}
