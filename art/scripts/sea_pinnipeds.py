"""The California sea lion, sitting up on its fore flippers. Sizes and recognisable details are in docs/assets/briefs/sea-life.md."""

from math import cos, pi, sin

import sea_curve as C
import sea_rig
import sea_shapes as S
import sea_whales

N = 16
NECK, HEAD, REAR, HIPS = "Neck", "Head", "Rear0", "Rear1"
BRISTLE, NOSE = "horn_cream", "rubber"


def _whiskers(sea, head, roots, reach, radius, colour):
    """Stiff bristles from points on the left of the muzzle, each pointing along `reach`, and their mirrors."""
    for i, (x, y, z) in enumerate(roots):
        hit = C.surface_of(sea, x, y - 1.0, z, (0, 1, 0))
        root = (hit.x / sea.length, hit.y / sea.length, hit.z / sea.length)
        sunk = (root[0], root[1] + 0.006, root[2])
        end = tuple(a + b for a, b in zip(root, reach))
        C.both(sea, C.spike(sea, f"whisker{i}", S.BODY, [sunk, end], radius, colour, 3), head)


# ----------------------------------------------------------------------------------------------------------------------
# Sea lion
# ----------------------------------------------------------------------------------------------------------------------
LION_L = 2.2
LION_COAT, LION_PALE, LION_SKIN = "brown_coat", "fabric_brown", "dark_brown"
# the middle line from the nose to the tail: y, z, height above, depth below, half width, power
LION = ((-.372, .548, .012, .014, .018, 2.2), (-.352, .550, .026, .026, .029, 2.6), (-.315, .551, .030, .034, .033, 2.6),
        (-.285, .556, .035, .042, .038, 2.4), (-.252, .570, .058, .050, .055, 2.3), (-.212, .574, .060, .056, .062, 2.2),
        (-.172, .558, .055, .062, .061, 2.1), (-.130, .515, .056, .070, .060, 2.0), (-.098, .450, .064, .082, .068, 2.0),
        (-.072, .372, .076, .100, .086, 2.0), (-.040, .296, .094, .112, .106, 2.0), (.015, .238, .110, .118, .120, 2.0),
        (.090, .190, .112, .112, .116, 2.0), (.170, .142, .098, .096, .100, 2.0), (.245, .102, .078, .078, .082, 2.0),
        (.310, .070, .054, .058, .058, 2.0), (.360, .052, .030, .032, .032, 2.0), (.392, .044, .006, .006, .006, 2.0))
LION_BONES = ((NECK, -.045, .300, sea_rig.BODY_BONE), (HEAD, -.160, .530, NECK), (REAR, .120, .175, sea_rig.BODY_BONE),
              (HIPS, .270, .090, REAR))
LION_STRETCH = ((HEAD, 6.0), (NECK, 8.5), (sea_rig.BODY_BONE, 11.5), (REAR, 13.5), (HIPS, 15.5))


def _lion_coat(i, band):
    if i < 3:
        return LION_PALE
    return LION_PALE if band >= 7 and i < 11 else LION_COAT


def _lion_face(sea, head):
    nose = C.point(sea, 0, -.372, .553)
    sea.add(sea_whales.knob("nose", S.BODY, nose, (0, -1, .25), .0140 * sea.length, .0070 * sea.length, NOSE), head)
    body = sea.shell(S.BODY)
    path = [C.point(sea, 0, y, z) for y, z in ((-.385, .534), (-.350, .528), (-.315, .526), (-.284, .526), (-.255, .515))]
    S.line(body, [(p.y, p.z) for p in path], .007 * sea.length, NOSE)
    _whiskers(sea, head, ((.016, -.36, .542), (.017, -.36, .530)), (.040, -.010, -.018), .0022, BRISTLE)
    S.eyes(sea, S.BODY, .5 - .262, .588, .0120, S.BLACK, S.BLACK, head)
    _lion_ears(sea, head)


def _lion_ears(sea, head):
    """Small thin leaves low behind the eyes, lying back and down against the head (about 1.2 % of the length): a seal has none."""
    sections = []
    for y, z, tall, thick, out in EAR:
        x = C.surface_of(sea, 1.0, y, z, (-1, 0, 0)).x / sea.length + out
        sections.append(((x, y - tall * .35, z + tall), (x, y + tall * .35, z - tall), thick, (1, 0, 0)))
    C.both(sea, C.paddle(sea, "ear", sections, LION_PALE, LION_PALE), head)


# the ear from root to tip: y, z, half height, thickness, how far its middle stands off the skin
EAR = ((-.238, .575, .0050, .0060, -.0008), (-.229, .570, .0055, .0042, .0036), (-.219, .563, .0014, .0016, .0048))
LION_FORE = (((.060, -.100, .272), (.066, .075, .232), .060, (1, 0, 0)), ((.110, -.110, .165), (.104, .036, .140), .046, (1, 0, 0)),
             ((.128, -.116, .070), (.120, .000, .055), .034, (1, 0, .2)), ((.150, -.130, .022), (.152, .010, .020), .030, (.3, 0, 1)),
             ((.222, -.092, .012), (.200, .030, .012), .018, (0, 0, 1)), ((.318, -.006, .008), (.296, .034, .008), .009, (0, 0, 1)))
LION_HIND = (((.034, .240, .048), (.060, .305, .048), .046, (0, 0, 1)), ((.082, .200, .026), (.124, .252, .026), .032, (0, 0, 1)),
             ((.118, .148, .018), (.196, .206, .018), .024, (0, 0, 1)), ((.140, .108, .014), (.244, .166, .014), .018, (0, 0, 1)))
LION_PIVOT, LION_TIP, LION_BEHIND = (.045, .268, .048), (.192, .137, .014), (.026, .385, .048)
LION_JOINTS = ((.070, -.020, .240), (.130, -.108, .045), (.305, .012, .008))
LION_PITCH = 27                      # degrees the body turns to lie level in the water


def _lion_swim(p, t):
    """The body level and stretched, the fore flippers beating together like wings, the hind ones trailing."""
    w = 2 * pi * t
    pitch = LION_PITCH + 2 * sin(w)
    p.turn(sea_rig.BODY_BONE, (1, 0, 0), pitch)
    p.turn(NECK, (1, 0, 0), 31 - 3 * sin(w))
    p.turn(HEAD, (1, 0, 0), -54)
    p.turn(REAR, (1, 0, 0), 2.5 * sin(w - 1.2))
    for _, tag in C.SIDES:
        p.turn(f"Fore_{tag}", (0, 0, 1), 18 if tag == "L" else -18)
    C.beat(p, LION_JOINTS, 56 + 32 * sin(w), 18 * sin(w - 1.6), .9)
    C.trail(p, LION_L, LION_PIVOT, LION_TIP, LION_BEHIND, pitch + 2.5 * sin(w - 1.2), 5 * sin(w - 2.4))


def _lion_idle(p, t):
    """Sitting up: breathing, the head raised and turned to look about."""
    w = 2 * pi * t
    breath = .5 + .5 * sin(2 * w)
    p.turn(NECK, (1, 0, 0), -5 * (.5 - .5 * cos(w)))
    p.turn(NECK, (0, 0, 1), 9 * sin(w) ** 3)
    p.turn(HEAD, (0, 0, 1), 20 * sin(w) ** 3)
    p.turn(HEAD, (1, 0, 0), -6 * (.5 - .5 * cos(w)))
    p.move(NECK, (0, 0, .006 * breath))


def sea_lion(ident):
    sea = S.Sea(ident, LION_L, centred=True)
    skin = C.spine(sea, LION, LION_BONES, LION_STRETCH)
    head = sea_rig.rigid(HEAD)
    sea.add(C.loft(sea, LION, N, _lion_coat, LION_PALE, LION_COAT), skin)
    _lion_face(sea, head)
    C.fore(sea, LION_FORE, LION_JOINTS, skin, LION_SKIN)
    C.hind(sea, LION_HIND, (4, .024), LION_PIVOT, HIPS, LION_SKIN)
    sea.clips = [("Swim", _lion_swim, 36, sea_rig.FPS), ("Idle", _lion_idle, 96, sea_rig.FPS)]
    return sea
