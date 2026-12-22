"""The looks of the first-person hands, one entry per race: every size (metres) and palette colour name that fp_hands.py builds from, plus the
joint names of the pair. No Blender here, so the data can be tested without it.

Stations along the arm are (position, half width, half depth). Forearm positions are fractions of the way from the elbow to the wrist; hand
positions are metres past the wrist joint. Finger and thumb half widths are given where named: base (just past the knuckle), pip, dip, pad, end."""

DIGITS = ("index", "middle", "ring", "pinky", "thumb")
SIDES = ("l", "r")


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
                    (0.52, .0140, .0122), (0.65, .0125, .0107), (0.76, .0112, .0093), (0.83, .0108, .0087)],
        "elbow_cap": [(-.0150, .45), (-.0095, .80)],            # (metres behind the elbow joint, share of its size)
        "elbow_tip": -.0180,
        # past the wrist: (metres, half width, half depth, centre y offset from the wrist joint, hand weight)
        "wrist": [(-.0220, .0112, .0086, .0000, .08), (-.0110, .0113, .0083, .0000, .24), (-.0052, .0118, .0084, -.0001, .37), (.0000, .0122, .0085, -.0003, .52)],
        # the palm: (metres, half width, top, bottom, centre y offset, share of the knuckles' columns,
        #            then under the hand: ball of the thumb, heel pad, hollow)
        "palm": [(.0110, .0142, .0090, .0093, -.0008, .15, .0030, .0026, .0000), (.0300, .0178, .0090, .0092, -.0022, .45, .0058, .0034, .0008),
                 (.0440, .0201, .0086, .0090, -.0032, .66, .0048, .0026, .0024), (.0590, .0222, .0080, .0086, -.0038, .88, .0018, .0014, .0026),
                 (.0720, .0236, .0075, .0080, -.0042, 1.0, .0010, .0012, .0006)],
        "knuckle": {"crown": .0092, "valley": .0050, "under": .0096, "web": .0030, "web_top": .0034, "web_under": .0050},
        "tendon": .0011,                            # how far a tendon stands on the back of the hand (and half that sinks between)
        "finger": {"base": .0078, "pip": .0068, "dip": .0060, "pad": .0068, "end": .0042, "flat": .98,
                   "joint": .0055, "crease": .0015, "bulge": .0009},
        "spread": {"index": -.0016, "middle": .0000, "ring": .0018},   # the tips stand this far further apart than the joints
        "length": {"index": 1.0, "middle": 1.0, "ring": 1.0},          # of the distance to the leaf joint
        "thumb": {"ball": .0108, "base": .0087, "pip": .0076, "dip": .0064, "pad": .0071, "end": .0046, "flat": .90,
                  "joint": .0065, "crease": .0008, "bulge": .0008, "thenar": 1.16},
        "grip_handle": .015,
    },
}
