"""The walrus: a short round head on a very thick neck, two fat whisker pads, long tusks. Sizes and recognisable details are in
docs/assets/briefs/sea-life.md.
"""

from math import cos, pi, sin

import sea_curve as C
import sea_rig
import sea_shapes as S

N = 16
NECK, HEAD, REAR, HIPS = "Neck", "Head", "Rear0", "Rear1"
WALRUS_L = 3.2
HIDE, FOLD, PAD, WART, TUSK = "rust", "rust_dark", "skin_tan", "skin_dark", "horn_cream"
# the middle line from behind the muzzle to the tail: y, z, height above, depth below, half width, power. The back rises smoothly from the crown to
# the shoulders, and the neck is nearly as deep as the body
WALRUS = ((-.430, .305, .048, .052, .056, 2.6), (-.405, .316, .070, .072, .068, 2.4), (-.370, .325, .082, .092, .074, 2.3),
          (-.320, .322, .092, .114, .094, 2.2), (-.260, .308, .112, .128, .122, 2.2), (-.190, .290, .136, .156, .154, 2.1),
          (-.110, .272, .158, .174, .180, 2.1), (-.025, .252, .174, .178, .194, 2.0), (.110, .215, .168, .158, .180, 2.0),
          (.232, .175, .136, .132, .148, 2.0), (.338, .126, .098, .102, .110, 2.0), (.436, .090, .064, .066, .072, 2.0),
          (.492, .072, .032, .034, .040, 2.0))
WALRUS_BONES = ((NECK, -.140, .290, sea_rig.BODY_BONE), (HEAD, -.300, .322, NECK), (REAR, .130, .210, sea_rig.BODY_BONE),
                (HIPS, .320, .135, REAR))
WALRUS_STRETCH = ((HEAD, 2.5), (NECK, 5.0), (sea_rig.BODY_BONE, 7.0), (REAR, 9.0), (HIPS, 11.0))
# (row, band, size) of the rougher patches of the hide, both sides
WARTS = ((6, 3, .6), (7, 1, .6), (7, 5, .5), (8, 2, .8), (8, 4, .55), (9, 1, .55), (9, 3, .65), (10, 5, .6), (10, 2, .5),
         (6, 6, .5), (11, 3, .5), (4, 2, .45))
# the creases of the neck: short arcs down its sides, (y, z)
CREASES = (((-.318, .372), (-.296, .330), (-.292, .280), (-.306, .236)), ((-.262, .388), (-.236, .330), (-.232, .262), (-.250, .200)),
           ((-.196, .380), (-.172, .320), (-.168, .250), (-.190, .180)))
# the whisker pads: the left one's middle and (half width, half depth, half height)
PAD_AT, PAD_SIZE = (.038, -.452, .290), (.050, .042, .057)
BRISTLES = (.018, .001, -.016, -.033)            # the heights of the rows on a pad, from its middle
BRISTLE_X = (-.028, -.012, .006, .023)
TUSK_LINE = ((.028, -.450, .262), (.028, -.460, .212), (.025, -.464, .160), (.021, -.462, .104))
FORE = (((.090, -.230, .230), (.100, -.045, .200), .070, (1, 0, 0)), ((.166, -.240, .130), (.160, -.072, .112), .052, (1, 0, .1)),
        ((.188, -.250, .050), (.180, -.100, .040), .044, (1, 0, .3)), ((.220, -.262, .022), (.215, -.092, .020), .034, (.2, 0, 1)),
        ((.310, -.236, .014), (.292, -.080, .014), .022, (0, 0, 1)), ((.358, -.190, .010), (.340, -.100, .010), .012, (0, 0, 1)))
JOINTS = ((.115, -.150, .210), (.190, -.180, .040), (.350, -.150, .010))
HIND = (((.034, .305, .056), (.066, .385, .056), .056, (0, 0, 1)), ((.092, .262, .030), (.146, .335, .030), .038, (0, 0, 1)),
        ((.138, .214, .018), (.228, .292, .018), .024, (0, 0, 1)), ((.166, .178, .013), (.272, .262, .013), .018, (0, 0, 1)))
PIVOT, TIP, BEHIND = (.050, .330, .058), (.219, .220, .013), (.050, .495, .080)
PITCH = 14                           # degrees the body turns to lie level in the water


def _crease_colour(sea):
    body = sea.shell(S.BODY)
    for arc in CREASES:
        S.line(body, [(y * sea.length, z * sea.length) for y, z in arc], .007 * sea.length, FOLD)


def _hide(sea):
    """Blotches of bare, rougher skin, mirrored."""
    body = sea.shell(S.BODY)
    for row, band, size in WARTS:
        for j in ((band - 1) % N, (N - 1 - band) % N):
            S.patch(body, 2 + row * N + j, WART, size, S.Y)


def _muzzle(sea, head):
    """Two fat pads side by side with a cleft between them, the nostrils on top and many short stiff whiskers in front."""
    left = C.puff(sea, "pad", PAD_AT, PAD_SIZE, PAD)
    x, y, z = PAD_AT
    C.dot(sea, left, (x - .012, y - .010, .6), (0, 0, -1), .6, "rubber")
    bristles = []
    for i, up in enumerate(BRISTLES):
        for k, across in enumerate(BRISTLE_X):
            found = S.hit(left, C.point(sea, x + across, -1.0, z + up), S.Y)
            if found is None:
                continue
            root = (found[0].x / sea.length, found[0].y / sea.length, found[0].z / sea.length)
            end = (root[0] + across * .1, root[1] - .014, root[2] - .007)
            sunk = (root[0], root[1] + .005, root[2])
            bristles.append(C.spike(sea, f"whisker{i}{k}", "pad", [sunk, end], .0024, TUSK, 3))
    for shell in [left, *bristles]:
        C.both(sea, shell, head)


def _face(sea, head):
    _muzzle(sea, head)
    S.eyes(sea, S.BODY, .5 - .383, .362, .0105, S.BLACK, S.BLACK, head)
    C.both(sea, C.spike(sea, "tusk", S.BODY, TUSK_LINE, .0118, TUSK, 6), head)


def _swim(p, t):
    """Level in the water: the fore flippers beat, the hind ones trail and swing the hind end from side to side."""
    w = 2 * pi * t
    pitch = PITCH + 2 * sin(w)
    p.turn(sea_rig.BODY_BONE, (1, 0, 0), pitch)
    p.turn(HEAD, (1, 0, 0), -pitch)
    p.turn(REAR, (1, 0, 0), 4)
    p.turn(HIPS, (1, 0, 0), 3)
    p.turn(REAR, (0, 0, 1), 4 * sin(w - .6))
    p.turn(HIPS, (0, 0, 1), 5 * sin(w - 1.3))
    for side, tag in C.SIDES:
        p.turn(f"Fore_{tag}", (0, 0, 1), side * 30)
    C.beat(p, JOINTS, 36 + 22 * sin(w), 16 * sin(w - 1.6), .85)
    C.trail(p, WALRUS_L, PIVOT, TIP, BEHIND, pitch + 7, 9 * sin(w - 2.0))


def _idle(p, t):
    w = 2 * pi * t
    breath = .5 + .5 * sin(2 * w)
    p.turn(NECK, (1, 0, 0), -6 * (.5 - .5 * cos(w)))
    p.turn(NECK, (0, 0, 1), 5 * sin(w) ** 3)
    p.turn(HEAD, (0, 0, 1), 10 * sin(w) ** 3)
    p.turn(HEAD, (1, 0, 0), -5 * (.5 - .5 * cos(w)))
    p.move(NECK, (0, 0, .010 * breath))


def walrus(ident):
    sea = S.Sea(ident, WALRUS_L, centred=True)
    skin = C.spine(sea, WALRUS, WALRUS_BONES, WALRUS_STRETCH)
    head = sea_rig.rigid(HEAD)
    sea.add(C.loft(sea, WALRUS, N, lambda i, band: HIDE, PAD, HIDE), skin)
    _hide(sea)
    _crease_colour(sea)
    _face(sea, head)
    C.fore(sea, FORE, JOINTS, skin, FOLD)
    C.hind(sea, HIND, (5, .022), PIVOT, HIPS, FOLD)
    sea.clips = [("Swim", _swim, 48, sea_rig.FPS), ("Idle", _idle, 96, sea_rig.FPS)]
    return sea
