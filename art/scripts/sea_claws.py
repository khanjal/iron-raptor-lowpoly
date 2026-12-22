"""The American lobster's two claws (metres): a crusher and a slimmer cutter on short thick arms. Sizes are in docs/assets/briefs/sea-life.md."""

from dataclasses import dataclass
from math import cos, pi, sin

import sea_crab
import sea_rig
import sea_shapes as S

V, TAU = S.V, 2 * pi
# (share of the palm's length, share of its half width, share of its half thickness)
PALM = ((-.04, .45, .50), (.14, .84, .84), (.42, 1.0, 1.0), (.72, .98, .95), (1.0, .82, .70))
# along a finger: (share of its length, how far out of the hinge line, half width, the inner corner's reach); the reach going in and out makes blunt teeth
FINGER = ((0, 1.00, 1.0, 1.0), (.22, 1.22, .86, 1.45), (.38, 1.24, .72, .75), (.55, 1.14, .66, 1.40), (.70, .96, .52, .72), (.85, .66, .38, 1.15),
          (1.0, .24, .10, 1.0))


@dataclass
class Claw:
    """One claw on the left side: the arm's joints, the palm's end, the length of the fingers, the palm's half width and half thickness, the fingers'
    root half width, and the colours (top, sides, underside, tips, joints)."""
    shoulder: tuple
    elbow: tuple
    wrist: tuple
    end: tuple
    fingers: float
    wide: float
    thick: float
    root: float
    arm: tuple
    colours: tuple


def _ring(mid, across, half, up, n=8):
    return [mid + across * (half * sin(TAU * j / n)) + S.Z * (up * cos(TAU * j / n)) for j in range(n)]


def _paint(top, side, under, j, n=8):
    band = S.band_of(j, n) if j >= 0 else 1
    if band <= 1:
        return top
    return under if band >= n // 2 - 1 else side


def _finger(name, spec, root, ahead, inward, size, on):
    """A short curved finger from `root`, bowing away from the other and coming back to the tip; `inward` points to the gap."""
    top, _side, under, tip, _joint = spec.colours
    half = spec.root * size
    rings = []
    for s, out, w, tooth in FINGER:
        mid = root + ahead * (spec.fingers * s) - inward * (spec.wide * .46 * (out - 1.0) + spec.wide * .02)
        r = half * w
        rings.append([mid + inward * (r * tooth), mid + S.Z * (r * .9), mid - inward * r, mid - S.Z * (r * .9)])
    last = len(FINGER) - 2

    def paint(i, j):
        if i >= last - 1:
            return tip
        return top if j in (0, 1) and i >= 0 else under

    return S.loft(name, rings, paint, on=on)


def claw(sea, tag, side, spec):
    """Arm, forearm, a long deep palm, the fixed finger and the thicker hinged one on the inner side, a small gap between them."""
    at = lambda p: V((side * p[0], p[1], p[2]))
    shoulder, elbow, wrist, end = (at(p) for p in (spec.shoulder, spec.elbow, spec.wrist, spec.end))
    ahead = (end - wrist).normalized()
    across = S.Z.cross(ahead).normalized()
    inward = across if across.x * side < 0 else -across
    hinge = end + inward * (spec.wide * .45)
    top, side_colour, under, _tip, joint = spec.colours
    names = (f"Claw{tag}a", f"Claw{tag}h", f"Claw{tag}f")
    for name, head, parent in ((names[0], shoulder, sea_rig.BODY_BONE), (names[1], wrist, names[0]), (names[2], hinge, names[1])):
        sea.bones.append((name, head, parent))
    arm, hand, finger = (sea_rig.rigid(n) for n in names)
    key = f"claw{tag}"
    at_shoulder, at_elbow, at_wrist = spec.arm
    upper = sea_crab.prism(f"{key}_arm", shoulder, elbow, at_shoulder, at_elbow, side_colour, S.BODY, sides=6, joint=joint)
    sea.add(upper, arm)
    sea.add(sea_crab.prism(f"{key}_fore", elbow, wrist, at_elbow, at_wrist, side_colour, upper.name, sides=6, joint=joint), arm)
    rings = [_ring(wrist.lerp(end, s), across, spec.wide * w, spec.thick * t) for s, w, t in PALM]
    palm = S.loft(f"{key}_hand", rings, lambda i, j: _paint(top, side_colour, under, j), on=f"{key}_fore")
    sea.add(palm, hand)
    base = end - ahead * (spec.root * .9)
    for name, offset, size, skin in ((f"{key}_fixed", -.50, .90, hand), (f"{key}_move", .50, 1.12, finger)):
        root = base + inward * (spec.wide * offset)
        sea.add(_finger(name, spec, root, ahead, inward * (1 if offset < 0 else -1), size, palm.name), skin)
