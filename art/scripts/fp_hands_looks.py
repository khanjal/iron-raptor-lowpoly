"""The looks of the first-person hands, one entry per race: every size and palette color name that fp_hands.py builds from, plus the joint
names of the pair. No Blender here, so the data can be tested without it. cage_hands.hand() takes such an entry as its look."""

DIGITS = ("index", "middle", "ring", "pinky", "thumb")
SIDES = ("l", "r")

# Empty child nodes of the left arm, for the game's display: (name, joint). Shared by every race. Each has +Z straight out of the skin (the tips:
# out of the nail side) and +Y toward the fingertips, as set in Blender.
MARKERS = (("Forearm_1", "lowerarm_l"), ("Forearm_2", "lowerarm_l"), ("Forearm_3", "lowerarm_l"), ("Hand", "hand_l"),
           ("Tip_Primary", "index_03_l"), ("Tip_Secondary", "ring_03_l"))
MARKER_LIFT = 0.001                                # m above the surface

# Millimetres from the wrist: (along the arm, toward the thumb, up). A ring is its position along, then its points from the thumb side to the
# little finger's side as (toward the thumb, up): four over the top, four under; last the share of the joint that comes next.
GREY_SHAPE = {
    "arm": [  # along, half width, top, under, share of the hand joint
        (-268, 7.0, 6.0, 7.0, 0), (-255, 14.0, 11.6, 13.0, 0), (-216, 17.2, 14.0, 15.6, 0), (-168, 17.4, 14.2, 15.4, 0),
        (-124, 16.4, 13.4, 14.2, 0), (-80, 14.9, 12.2, 12.6, 0), (-44, 13.4, 11.0, 11.0, .35), (-18, 12.6, 10.0, 10.0, .47)],
    # the two middle points of a row stand this share of the half width out; the outer ones this share of the height, over and under
    "arm_square": (.52, 1.06, .78),
    "palm": [
        (0, ((13.4, 8.6), (6.0, 9.4), (-5.2, 9.4), (-12.4, 8.6)), ((12.2, -10.4), (4.6, -11.2), (-4.4, -10.6), (-12.4, -7.8)), .52),
        (14, ((19.6, 5.6), (7.4, 9.4), (-5.8, 9.4), (-14.8, 8.4)), ((13.0, -15.6), (2.4, -13.8), (-6.0, -12.4), (-14.8, -9.4)), .59),
        (52, ((28.2, 6.8), (11.4, 9.2), (-4.6, 9.2), (-18.2, 7.6)), ((18.6, -12.8), (4.6, -9.6), (-6.4, -9.2), (-18.2, -9.2)), 1),
        (67, ((28.6, 6.8), (12.6, 9.2), (-4.2, 9.0), (-19.4, 6.6)), ((25.8, -9.8), (11.0, -10.0), (-4.6, -10.0), (-19.6, -9.2)), 1)],
    # the knuckles: a ring like the palm's
    "knuckle": (77.2, ((28.8, 7.4), (12.7, 8.2), (-4.2, 8.0), (-19.8, 6.6)), ((27.2, -10.1), (12.0, -10.7), (-4.4, -10.7), (-19.7, -9.7))),
    # the finger roots, thumb side to little side: the outer edge, a web, a web, the outer edge; on the back and in the palm
    "roots": (((86, 28.0, 7.0), (87, 12.7, 8.6), (86, -4.2, 8.4), (84, -19.4, 6.0)),
              ((90.4, 27.6, -9.2), (91.4, 12.7, -10.4), (90.4, -4.2, -10.4), (88.4, -19.2, -8.8))),
    "bend": (.78, .24),             # share of the hand joint at the knuckle ring and at the finger roots
    # a finger's creases: the share of the outer bone at a joint's ring, and of the next bone at the ring before a joint
    "crease": (.56, .17),
    # past the root: (joint, share of the way to the next, half width, back, pad)
    "finger": [(1, .39, 6.4, 6.4, 6.7), (2, .0, 6.3, 6.1, 6.9), (2, .3, 5.7, 5.4, 7.6), (3, .0, 5.6, 5.1, 5.7), (3, .55, 5.2, 4.5, 5.4),
               (3, .94, 4.1, 3.2, 4.3), (3, 1.27, 1.7, 1.2, 1.8)],
    # the thumb: (joint, share, toward the index finger, away from it, nail side, pad side)
    "thumb": [(2, .05, 7.8, 7.4, 7.2, 8.4), (2, .52, 6.4, 6.4, 6.0, 6.6), (3, .0, 6.7, 6.7, 5.9, 6.2),
              (3, .45, 6.9, 6.9, 5.4, 6.3), (3, .88, 5.4, 5.4, 4.0, 5.0), (3, 1.18, 2.6, 2.6, 1.7, 2.4)],
    # its first ring, the ball: away from the index finger and toward it on the nail side, then toward it and away on the pad side
    "ball": ((25, 35.5, -16), (51.5, 31.5, -7.5), (49, 19, -20.5), (25.5, 25, -31)),
    "thumb_pad": (0, -.7, -.7),     # where the thumb's pad looks
    "lead": (-14, .65),             # the bodies' hand only: its ring inside the arm (along, share of the arm end's size)
    "thumb_from": 1,                # the palm ring its open quad starts at
    # share of the thumb's first joint: the open quad's near end, its far end, the ball's four points
    "thumb_hold": (.22, .30, (.82, .56, .66, .84)),
    "display": {"forearm": ((-150, -70), 25, 0), "hand": ((22, 50), 25, 1)},     # (from, to), width, middle toward the thumb
}


def joint_names():
    """The pair's joints in the bodies' order: root, the left arm and hand, the right, then the two slots."""
    names = ["root"]
    for side in SIDES:
        names += [f"lowerarm_{side}", f"hand_{side}"]
        for digit in ("index", "middle", "pinky", "ring", "thumb"):          # the order of art/data/ual_skeleton.json
            names += [f"{digit}_{n}_{side}" for n in ("01", "02", "03", "04_leaf")]
    return names + ["HandSlot_L", "HandSlot_R"]


# The sleeves (fp_hands_sleeves.py): rings from the back end to the mouth, (mm from the wrist, mm off the skin as (top, thumb side, under, little
# side), color role of the band up to the next ring). The last ring is under the skin (less than 0), so that the cloth ends on the arm.
SLEEVE_SIDES = 10


def round_rings(*rows):
    return [(x, (ease,) * 4, role) for x, ease, role in rows]


SLEEVES = {
    "leader": round_rings((-270, 4, "sleeve"), (-254, 4, "sleeve"), (-236, 4.2, "sleeve"), (-216, 4, "sleeve"), (-168, 4, "sleeve"), (-124, 4, "sleeve"), (-92, 3.8, "sleeve"),
                          (-57, 3.2, "cuff"), (-55, 5.5, "cuff"), (-36, 5, "cuff"), (-33, -.6, "cuff")),
    "scout": round_rings((-270, 4, "sleeve"), (-254, 5, "sleeve"), (-216, 6.5, "sleeve"), (-168, 7, "sleeve"), (-124, 6, "sleeve"), (-92, 4.5, "sleeve"),
                         (-57, 3, "cuff"), (-55, 6.5, "cuff"), (-36, 5.5, "cuff"), (-33, -.6, "cuff")),
    # the coat's sleeve ends halfway down the forearm, turned up, as the medic's body wears it
    "medic": round_rings((-270, 3, "sleeve"), (-254, 3.5, "sleeve"), (-216, 3.5, "sleeve"), (-175, 3.5, "sleeve"), (-146, 3, "cuff"), (-144, 6.5, "cuff"),
                         (-98, 7, "cuff"), (-96, -.6, "cuff")),
    # a wide bell that hangs on the little finger's side, lined; the forearm shows inside
    "elder": [(-270, (3, 3, 3, 3), "sleeve"), (-254, (3, 3, 4, 4), "sleeve"), (-216, (4, 4, 6, 7), "sleeve"), (-168, (6, 6, 9, 12), "sleeve"),
              (-124, (9, 10, 15, 22), "sleeve"), (-76, (13, 18, 24, 40), "cuff"), (-60, (15, 21, 28, 48), "cuff"), (-61, (12.5, 18.5, 25.5, 45.5), "lining"),
              (-76, (10, 15, 21, 37), "lining"), (-124, (4, 5, 7, 10), "lining"), (-168, (-.6, -.6, -.6, -.6), "lining")],
}

LOOKS = {
    "grey": {
        "id": "FP_Grey_01",
        "body": "GP_Grey_01",                       # its armature's scale gives the joints' real places
        "eye": (0.0, -0.091, 1.207),                # in the body's space: becomes the origin
        "upperarm": (0.132, 0.045, 0.993),          # the shoulder, in the body's space
        "colors": {"skin": "alien_grey"},
        "fingers": ("index", "middle", "ring"),     # the digits with skin, thumb side first (the thumb is separate)
        "shape": GREY_SHAPE,
        "arm": True,                                # with the closed forearm (the bodies' hands go without)
        "under": .0096,                             # m: how far the palm reaches below the wrist joint at the knuckles
        "ball": .030,                               # the radius of the round thing the Hold clip holds
    },
}


def _of(number, name, skin, **cloth):
    """Another Grey's pair: the plain Grey's joints and hand, in the colors of the body GP_Grey_<number>, with its sleeve."""
    look = dict(LOOKS["grey"], id=f"FP_Grey_{number}", colors={"skin": skin, **cloth})
    return dict(look, sleeve=SLEEVES[name]) if name in SLEEVES else look


# the colors are those of each body's first scheme (grey_cast.SCHEMES); the scout's hand is its glove
LOOKS.update({
    "grey_worker": _of("02", "worker", "alien_grey"),
    "grey_leader": _of("03", "leader", "hair_grey", sleeve="alien_dark", cuff="alien_gold"),
    "grey_elder": _of("04", "elder", "wood_grey", sleeve="fabric_red", cuff="alien_gold", lining="shadow"),
    "grey_scout": _of("05", "scout", "rubber", sleeve="office_dark", cuff="rubber"),
    "grey_medic": _of("06", "medic", "metal_galv", sleeve="enamel_white", cuff="trailer_teal"),
})
