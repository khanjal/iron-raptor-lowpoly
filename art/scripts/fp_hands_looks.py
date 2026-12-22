"""The looks of the first-person hands, one entry per race: every size (metres) and palette colour name that fp_hands.py builds from, plus the
joint names of the pair. No Blender here, so the data can be tested without it.

Stations along the arm are (position, half width, half depth). Forearm positions are fractions of the way from the elbow to the wrist; hand
positions are metres past the wrist joint. Finger and thumb half widths are given where named: base (just past the knuckle), pip, dip, pad, end."""

DIGITS = ("index", "middle", "ring", "pinky", "thumb")
SIDES = ("l", "r")

# Empty child nodes of the left arm, for the game's display: (name, joint). Shared by every race. Each has +Z straight out of the skin (the tips:
# out of the nail side) and +Y toward the fingertips, as set in Blender.
MARKERS = (("Forearm_1", "lowerarm_l"), ("Forearm_2", "lowerarm_l"), ("Forearm_3", "lowerarm_l"), ("Hand", "hand_l"),
           ("Tip_Primary", "index_03_l"), ("Tip_Secondary", "ring_03_l"))
MARKER_LIFT = 0.001                                # m above the surface

# How much of a hand the builder makes: the palm stations it keeps, sides of a digit, rings at a joint and the rings of the thumb's muscle.
DETAIL = {"full": {"palm": (0, 1, 2, 3, 4), "sides": 8, "joint_rings": 3},
          "light": {"palm": (0, 1, 2), "sides": 4, "joint_rings": 1}}       # for the bodies; count it without the forearms


def joint_names():
    """The pair's joints in the bodies' order: root, the left arm and hand, the right, then the two slots."""
    names = ["root"]
    for side in SIDES:
        names += [f"lowerarm_{side}", f"hand_{side}"]
        for digit in ("index", "middle", "pinky", "ring", "thumb"):          # the order of art/data/ual_skeleton.json
            names += [f"{digit}_{n}_{side}" for n in ("01", "02", "03", "04_leaf")]
    return names + ["HandSlot_L", "HandSlot_R"]


LOOKS = {
    "grey": {
        "id": "FP_Grey_01",
        "body": "GP_Grey_01",                       # its armature's scale gives the joints' real places
        "eye": (0.0, -0.091, 1.207),                # in the body's space: becomes the origin
        "upperarm": (0.132, 0.045, 0.993),          # the shoulder, in the body's space
        "colors": {"skin": "alien_grey", "crease": "alien_grey"},
        "fingers": ("index", "middle", "ring"),     # the digits with skin, thumb side first (the thumb is separate)
        "forearm": [(0.00, .0170, .0165), (0.11, .0180, .0170), (0.24, .0172, .0158), (0.38, .0156, .0140),
                    (0.52, .0140, .0122), (0.66, .0124, .0106), (0.76, .0112, .0093), (0.83, .0108, .0087)],
        "elbow_cap": [(-.0150, .45), (-.0095, .80)],            # (metres behind the elbow joint, share of its size)
        "elbow_tip": -.0180,
        # past the wrist: (metres, half width, half depth, centre y offset from the wrist joint, hand weight)
        "wrist": [(-.0220, .0112, .0086, .0000, .08), (-.0110, .0113, .0083, .0000, .24), (-.0052, .0118, .0084, -.0001, .37), (.0000, .0122, .0085, -.0003, .52)],
        # the palm: (metres, half width, top, bottom, centre y offset, share of the knuckles' columns,
        #            then under the hand: ball of the thumb, heel pad, hollow)
        "palm": [(.0110, .0142, .0090, .0093, -.0008, .15, .0042, .0040, .0000), (.0300, .0178, .0090, .0092, -.0022, .45, .0080, .0062, .0012),
                 (.0440, .0201, .0086, .0090, -.0032, .66, .0066, .0048, .0042), (.0590, .0222, .0080, .0086, -.0038, .88, .0026, .0024, .0040),
                 (.0720, .0236, .0075, .0080, -.0042, 1.0, .0016, .0018, .0010)],
        "knuckle": {"crown": .0092, "valley": .0050, "under": .0096, "web": .0030, "web_top": .0034, "web_under": .0050,
                    # each knuckle (further along, higher): an arc with the middle one foremost and highest
                    "arc": {"index": (-.0008, .0004), "middle": (.0034, .0024), "ring": (-.0044, -.0012)}},
        "tendon": .0011,                            # how far a tendon stands on the back of the hand (and half that sinks between)
        "finger": {"base": .0078, "pip": .0068, "dip": .0060, "pad": .0068, "end": .0042, "flat": .98,
                   "joint": .0055, "crease": .0015, "bulge": .0009},
        "spread": {"index": -.0016, "middle": .0000, "ring": .0018},   # the tips stand this far further apart than the joints
        "length": {"index": 1.0, "middle": 1.0, "ring": 1.0},          # of the distance to the leaf joint
        "thumb": {"ball": .0108, "base": .0087, "pip": .0076, "dip": .0064, "pad": .0071, "end": .0046, "flat": .90,
                  "joint": .0065, "crease": .0008, "bulge": .0008,
                  # the muscle from the wrist and palm up to the thumb: thickness, how far its underside hangs, its rings
                  "muscle": {"radius": .0145, "taper": .2, "web": .0055, "belly": .0032, "rings": (.30, .58, .82, 1.0)}},
        "grip_handle": .015,
        "ball": .030,                               # the radius of the round thing the Hold clip holds
        # the flat faces for the game's display: on the forearm between two of its stations (fractions of elbow to wrist), and on the back
        # of the hand over its first palm stations; half_width: how far to each side of the middle they are flat at most
        "display": {"forearm": {"from": .24, "to": .66, "half_width": .015, "height": .80},
                    "hand": {"stations": 3, "half_width": .016}},
    },
}
