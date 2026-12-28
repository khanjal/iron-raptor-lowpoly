"""How the fox sits, how it lies curled up and what it does when as it lies down and gets up: the tables of fox_rest_ends.py (SIT, CURL) and the plan that
cat_rest_moves.py works out the bodies from (PLANS, as cat_rest_plans.py has them for the cats). Lengths are in legs (the height of the shoulder), times in
seconds, turns (heading, pitch, roll) and ways (heading, elevation) in degrees. The moves are timed for its size: 1.15 times as long as a cat's.
"""

SIT = {
    "pitch": {"Hips": -44.3, "Spine": -55.5, "Chest": -60.3, "Neck1": -24.0, "Neck2": -4.0, "Head": 2.0},          # nose up
    "short": 0.94,                              # the trunk drawn together: each joint this share of its rest distance
    "fore": (0.123, 0.022),                     # a forepaw out from the middle, and behind the shoulder that carries it
    "hind": (0.285, 0.23),                      # a hind paw out from the middle, and behind the forepaws
    "haunch": (0.043, -0.061, -0.056),          # the hip joint out, back and up from where the skeleton has it: the haunches bulge
    "knee": (0.471, -1.0, 0.475),               # the way it points: out, back and up
    "tail": ((117.0, None), (43.0, None), (-9.0, None)),          # None: as low as the floor allows
}

CURL = {
    "turns": {"Hips": (-62, -16.3, -39.7), "Spine": (-19.7, 7.7, -57.3), "Chest": (20.8, 25.9, -30.4),
              "Neck1": (53.3, 9, -29.2), "Neck2": (112.1, 30.7, -24.8), "Head": (138.2, 10.8, -11.6)},
    "short": (0.683, 0.768, 0.789),           # the joints of the neck and the head drawn into the shoulders
    "joints": {"Spine": (0.088, -0.057, 0.043), "Chest": (0.164, -0.03, -0.071)},          # moved in their parent's axes, so that the back bends round
    "chin": 0.216,                             # the lowest of the head over the floor
    # a foreleg: its paw flat at (x, y) from the hips, toes to a heading; the leg comes to it from the chest along (heading, rise), the short bone over the
    # paw leans this share of the way from upright to the leg, which is rolled about its length
    "LF": (0.328, -0.597, 95.427, 68.037, -12.16, 0.302, 6.526),
    "RF": (0.428, -0.72, 102.811, 78.866, -13.064, 1.368, -5.312),
    # a hind leg: its hock from the hips and over the floor, the paw's turn, the way of the knee and the joint of the hip moved
    "LH": {"at": (0.139, -0.152, 0.068), "turn": (-61.2, 8.7, -66.4), "knee": (0.102, -0.79, 0.477), "haunch": (-0.008, -0.026, -0.016)},
    "RH": {"at": (0.295, -0.143, 0.0), "turn": (-63.4, -5.7, -93.2), "knee": (0.021, -1.299, -0.104), "haunch": (-0.003, 0.117, -0.031)},
    "tail": ((51.9, 4.2), (3, 9.5), (-41, -14.4)), "rolls": (-10.5, -12.3, -18.6),
}

DOWN = {
    "ends": ("sit", "sleep"), "seconds": 5.5,
    "turns": {
        "Hips": [(0.11, "sit"), (1.096, (-10.3, -16.7, -11.2)), (1.765, (-4.1, -10.6, 7)), (2.628, (-13.4, -31.8, -30.6)), (3.578, "sleep")],
        "Spine": [(0.11, "sit"), (1.119, (1.2, -16.2, 2)), (2.051, (2.7, -17.7, 4.2)), (2.665, (-10.4, -1, -23.3)), (2.888, (-26, 2.9, -1.5)),
                  (5.149, "sleep")],
        "Chest": [(0.11, "sit"), (1.082, (-14, -3.5, 6.1)), (2.041, (-0.3, -26.6, 8.1)), (2.85, (-45.5, -39.9, -32.4)), (3.224, (-53.5, -21.9, -62.2)),
                  (3.64, "sleep")],
        "Neck1": [(0.11, "sit"), (1.149, (-4.2, -10.2, 4.7)), (2.053, (-3.5, -18.6, 16.5)), (2.74, (-28.9, -15.3, -10.5)), (3.144, (-26.6, -4.2, -29.2)),
                  (4.151, "sleep")],
        "Neck2": [(0.11, "sit"), (1.15, (-0.3, -4.4, -2.3)), (2.012, (4, -10.7, 3.6)), (2.815, (-12, -11.7, -10.6)), (3.425, (11.1, -1.4, 4.4)),
                  (4.827, "sleep")],
        "Head": [(0.11, "sit"), (1.162, (-5.6, 1.2, -3.9)), (3.05, (-8.8, 4, 1.5)), (5.061, "sleep")],
    },
    "hips": [(0.11, "sit"), (1.06, (-0.119, -0.118, 0.646)), (1.83, (-0.125, -0.121, 0.601)), (2.66, (-0.479, 0.076, 0.502)), (3.478, "sleep")],
    "held": {
        "trunk": [(0.23, "sit"), (1.393, "stand"), (2.31, "stand"), (3.382, "sleep")],
        "neck": [(0.23, "sit"), (1.38, "stand"), (3.008, "stand"), (4.858, "sleep")],
        "haunch": [(0.11, "sit"), (0.881, "stand"), (2.344, "stand"), (3.252, "sleep")],
    },
    "knees": {
        "LH": [(0.11, "sit"), (0.92, (0.64, -1, -0.38)), (1.84, (0.55, -1, -0.18)), (2.53, (0.31, -1, 0.08)), (3.25, (0.39, -1, -0.31)), (3.75, "sleep")],
        "RH": [(0.11, "sit"), (0.92, (0.44, -1, 0.08)), (1.84, (0.2, -1, 0.35)), (2.53, (0.85, -1, -0.98)), (3.1, "sleep")],
    },
    "tail": [(0.11, "sit"), (1.15, ((115.6, -42.8), (97.3, -5.1), (39.3, -0.5))), (2.64, ((129.1, -14), (61.5, 13.6), (19.9, 3))), (3.55, ((133.1, -10),
             (78, 8), (40, 4))), (4.6, "sleep")],
    "feet": {
        "RF": ["sit", (0.744, 1.185, "step", "near", 0.056), (2.1, 2.46, "step", "ahead", 0.06), (3.886, 4.723, "step", "sleep", 0.036, (0.1, -0.073))],
        "LH": ["sit", (0.731, 1.122, "step", "under", 0.038), (2.918, 3.757, "slide", "sleep", 0.081, (0.174, 0.169))],
        "RH": ["sit", (1.139, 1.699, "step", "under", 0.071), (2.256, 3.053, "slide", "sleep", 0.1, (0.095, 0.176))],
        "LF": ["sit", (1.727, 2.114, "step", "near", 0.047), (2.505, 2.92, "step", "ahead", 0.051), (3.17, 3.689, "step", "sleep", 0.043, (0.052, -0.05))],
    },
}

UP = {
    "ends": ("sleep", "stand"), "seconds": 6.2,
    "turns": {
        "Hips": [(1.342, "sleep"), (2.05, (-3.1, -12.8, -9.3)), (2.788, (-0.2, 1.9, -8.3)), (3.91, (-2.5, 15.8, 5.1)), (4.48, (-7.3, 15.2, 2.6)),
                 (5.63, "stand")],
        "Spine": [(1.056, "sleep"), (1.569, (-24, -19.4, -31.2)), (1.779, (-10.1, -37.2, -37.2)), (2.793, (-0.7, -16.6, 3.5)), (3.91, (-2.2, 11.9, 12.1)),
                  (4.48, (-3, 18.7, 13.7)), (5.63, "stand")],
        "Chest": [(1.407, "sleep"), (1.559, (-20.1, 18.9, -38)), (2.381, (-17.5, -24.1, 3.4)), (2.727, (-14.8, -26.9, -6.5)), (3.91, (-11.9, 9.5, 25.7)),
                  (4.48, (-8.1, 6.8, 27.4)), (5.63, "stand")],
        "Neck1": [(0.888, "sleep"), (1.584, (-11.1, 12.6, -21.7)), (2.396, (-13.3, -15.4, 2.1)), (2.742, (-3.1, -16.9, -1.6)), (3.91, (-6, -3, 14)),
                  (4.48, (-5, -3, 14)), (5.63, "stand")],
        "Neck2": [(0.234, "sleep"), (1.785, (8.3, -2.3, -2.6)), (2.853, (-5.8, -12.7, -2.4)), (3.91, (-2, -8, 6)), (4.48, (-2, -8, 6)), (5.7, "stand")],
        "Head": [(0.11, "sleep"), (1.398, (-1.9, 6.7, -1.5)), (2.69, (-8.4, 2.8, -0.2)), (3.91, (0, -6, 0)), (4.48, (0, -6, 0)), (5.75, "stand")],
    },
    "hips": [(1.245, "sleep"), (1.854, (-0.451, 0.055, 0.487)), (2.851, (-0.074, -0.209, 0.697)), (4.02, (-0.107, 0.295, 0.968)),
             (4.54, (-0.107, 0.305, 0.967)), (5.63, "stand")],
    "held": {
        "trunk": [(0.748, "sleep"), (2.719, "stand")],
        "neck": [(0.227, "sleep"), (1.534, "stand")],
        "haunch": [(1.28, "sleep"), (2.743, "stand")],
    },
    "knees": {
        "LH": [(0.45, "sleep"), (1.0, (0.38, -1, 0)), (1.84, (0.47, -1, -0.18)), (2.64, (0.57, -1, 0.23)), (3.06, (0.6, -1, -0.92)), (4.25, "stand")],
        "RH": [(1.15, "sleep"), (1.84, (0.55, -1, -3.04)), (2.64, (0.13, -1, -0.86)), (3.39, (0.49, -1, 0.03)), (4.02, "stand")],
    },
    "tail": [(0.31, "sleep"), (1.72, ((135.5, -4.2), (96.7, 24.1), (42, 20.1))), (2.64, ((158.6, 21.4), (136, 30.4), (111.9, 32))), (3.91, ((171.8, 41.7),
             (180, 70), (180, 90))), (5.63, "stand")],
    "feet": {
        "RF": ["sleep", (0.402, 1.344, "step", "out", 0.045, (0.032, -0.289)), (4.612, 5.05, "step", "stand", 0.106, (-0.04, -0.014))],
        "LF": ["sleep", (1.09, 1.7, "step", "out", 0.038, (0.091, -0.013)), (5.06, 5.46, "step", "stand", 0.1, (0.03, 0.0))],
        "RH": ["sleep", (1.166, 1.628, "slide", "under", 0.034, (-0.064, -0.105)), (2.502, 2.994, "step", "stand", 0.077, (0.02, 0.0))],
        "LH": ["sleep", (0.415, 1.973, "slide", "under", 0.084, (0.305, 0.034)), (3.048, 3.545, "step", "stand", 0.126, (0.076, -0.038))],
    },
}

LIE = (-0.12, 0.23)                      # where it sleeps: its hips left and back of where they sat
# {way: its plan}: the paws' places on the floor from the sleeper's hips, with the heading of the toes, and the way that uses them
PLANS = {
    "down": {"down": DOWN, "places": {
        "LH": {"under": (0.592, -0.208, -6.836)},
        "RH": {"under": (0.314, -0.108, 3.606)},
        "LF": {"near": (0.19, -1.118, 3.094), "ahead": (0.014, -1.122, -11.757)},
        "RF": {"near": (-0.024, -1.379, -18.274), "ahead": (-0.194, -1.42, -21.385)},
    }},
    "up": {"up": UP, "places": {
        "LH": {"under": (0.358, -0.245, -24.586)},
        "RH": {"under": (0.289, 0.0, -2.389)},
        "LF": {"out": (0.106, -0.881, 15.308)},
        "RF": {"out": (0.045, -1.215, 57.917)},
    }},
}
