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
        "Hips": [(0.11, "sit"), (1.104, (-10, -16.9, -13.1)), (1.766, (-4.1, -10.3, -0.2)), (2.546, (-15.1, -37.8, -29.7)), (3.499, "sleep")],
        "Spine": [(0.11, "sit"), (1.124, (1.5, -15.2, 2.4)), (1.899, (1.6, -16.2, 3.4)), (2.658, (-11.6, -0.5, -29.6)), (3.308, (-26.2, 4.5, -1.1)),
                  (4.658, "sleep")],
        "Chest": [(0.11, "sit"), (1.081, (-15.5, -3.7, 6.8)), (1.951, (-3.5, -20.1, 9.7)), (2.792, (-49.4, -28.6, -24.5)), (3.191, (-55.4, -23, -58.2)),
                  (3.64, "sleep")],
        "Neck1": [(0.11, "sit"), (1.15, (0, -12, 0)), (2.88, (4, -10, -4)), (3.91, "sleep")],
        "Neck2": [(0.11, "sit"), (1.15, (0, 0, 0)), (2.88, (10, -6, -2)), (4.83, "sleep")],
        "Head": [(0.11, "sit"), (1.15, (0, 6, 0)), (2.88, (16, 4, 0)), (5.06, "sleep")],
    },
    "hips": [(0.11, "sit"), (1.064, (-0.12, -0.115, 0.648)), (1.84, (-0.119, -0.125, 0.605)), (2.69, (-0.47, 0.05, 0.504)), (3.467, "sleep")],
    "held": {
        "trunk": [(0.23, "sit"), (1.393, "stand"), (2.15, "stand"), (3.247, "sleep")],
        "neck": [(0.23, "sit"), (1.38, "stand"), (2.88, "stand"), (4.838, "sleep")],
        "haunch": [(0.11, "sit"), (0.869, "stand"), (2.08, "stand"), (3.207, "sleep")],
    },
    "knees": {
        "LH": [(0.11, "sit"), (0.92, (0.64, -1, -0.38)), (1.84, (0.55, -1, -0.18)), (2.53, (0.42, -1, -0.09)), (3.1, "sleep")],
        "RH": [(0.11, "sit"), (0.92, (0.44, -1, 0.08)), (1.84, (0.28, -1, 0.08)), (2.53, (0.52, -1, -0.42)), (3.1, "sleep")],
    },
    "tail": [(0.11, "sit"), (1.15, ((115.6, -42.8), (97.3, -5.1), (39.3, -0.5))), (2.64, ((129.1, -14), (61.5, 13.6), (19.9, 3))), (4.14, "sleep")],
    "feet": {
        "RF": ["sit", (0.748, 1.201, "step", "near", 0.053), (2.066, 2.401, "step", "ahead", 0.056), (3.893, 4.727, "step", "sleep", 0.034, (0.1, -0.073))],
        "LH": ["sit", (0.731, 1.122, "step", "under", 0.038), (3.029, 3.788, "slide", "sleep", 0.329, (0.182, 0.143))],
        "RH": ["sit", (1.12, 1.67, "step", "under", 0.08), (2.309, 3.091, "slide", "sleep", 0.118, (0.095, 0.12))],
        "LF": ["sit", (1.688, 2.106, "step", "near", 0.05), (2.411, 2.882, "step", "ahead", 0.049), (3.168, 3.713, "step", "sleep", 0.046, (0.027, -0.048))],
    },
}

UP = {
    "ends": ("sleep", "stand"), "seconds": 6.2,
    "turns": {
        "Hips": [(1.353, "sleep"), (2.05, (-3.2, -10, -10)), (2.803, (2.3, -3.3, -7.7)), (3.91, (-2.5, 15.8, 5.1)), (4.48, (-7.3, 15.2, 2.6)),
                 (5.63, "stand")],
        "Spine": [(1.004, "sleep"), (1.571, (-19.4, -18, -33.1)), (1.792, (-12, -38.3, -45.5)), (2.761, (-0.4, -10.4, 6.1)), (3.91, (-2.2, 11.9, 12.1)),
                  (4.48, (-3, 18.7, 13.7)), (5.63, "stand")],
        "Chest": [(1.344, "sleep"), (1.542, (-24.5, 15.8, -35.2)), (2.334, (-23.1, -26.7, 6.3)), (2.757, (-10.2, -24.6, -10.9)), (3.91, (-11.9, 9.5, 25.7)),
                  (4.48, (-8.1, 6.8, 27.4)), (5.63, "stand")],
        "Neck1": [(0.92, "sleep"), (1.95, (4, -12, -4)), (2.76, (0, -12, 0)), (3.91, (0, -26, 0)), (4.48, (0, -26, 0)), (5.75, "stand")],
        "Neck2": [(0.23, "sleep"), (1.61, (10, -6, -2)), (2.76, (0, 0, 0)), (3.91, (0, -14, 0)), (4.48, (0, -14, 0)), (5.75, "stand")],
        "Head": [(0.11, "sleep"), (1.49, (16, 4, 0)), (2.76, (0, 6, 0)), (3.91, (0, -6, 0)), (4.48, (0, -6, 0)), (5.75, "stand")],
    },
    "hips": [(1.27, "sleep"), (1.861, (-0.445, 0.03, 0.478)), (2.814, (-0.071, -0.203, 0.697)), (4.02, (-0.107, 0.295, 0.968)),
             (4.541, (-0.111, 0.299, 0.971)), (5.63, "stand")],
    "held": {
        "trunk": [(0.714, "sleep"), (2.702, "stand")],
        "neck": [(0.23, "sleep"), (1.61, "stand")],
        "haunch": [(1.258, "sleep"), (2.702, "stand")],
    },
    "knees": {
        "LH": [(1.15, "sleep"), (1.84, (0.28, -1, -0.54)), (2.64, (0.57, -1, 0.18)), (3.06, (0.66, -1, -0.55)), (4.25, "stand")],
        "RH": [(1.15, "sleep"), (1.84, (0.54, -1, -3.08)), (2.64, (0.04, -1, -0.56)), (3.39, (0.57, -1, -0.1)), (4.02, "stand")],
    },
    "tail": [(0.31, "sleep"), (1.72, ((135.5, -4.2), (96.7, 24.1), (42, 20.1))), (2.64, ((158.6, 21.4), (136, 30.4), (111.9, 32))), (3.91, ((171.8, 41.7),
             (180, 70), (180, 90))), (5.63, "stand")],
    "feet": {
        "RF": ["sleep", (0.399, 1.319, "step", "out", 0.055, (0.049, -0.275)), (4.6, 5.016, "step", "stand", 0.107, (-0.031, -0.006))],
        "LF": ["sleep", (1.08, 1.691, "step", "out", 0.039, (0.091, -0.005)), (5.06, 5.46, "step", "stand", 0.1, (0.03, 0.0))],
        "RH": ["sleep", (1.158, 1.59, "slide", "under", 0.035, (-0.067, -0.112)), (2.485, 2.991, "step", "stand", 0.08, (0.02, 0.0))],
        "LH": ["sleep", (0.38, 2.001, "slide", "under", 0.173, (0.186, 0.181)), (3.039, 3.522, "step", "stand", 0.121, (0.079, -0.039))],
    },
}

LIE = (-0.12, 0.23)                      # where it sleeps: its hips left and back of where they sat
# {way: its plan}: the paws' places on the floor from the sleeper's hips, with the heading of the toes, and the way that uses them
PLANS = {
    "down": {"down": DOWN, "places": {
        "LH": {"under": (0.593, -0.199, -12.521)},
        "RH": {"under": (0.308, -0.106, -14.133)},
        "LF": {"near": (0.195, -1.152, 18.648), "ahead": (0.003, -1.124, -28.319)},
        "RF": {"near": (-0.02, -1.375, -17.65), "ahead": (-0.201, -1.413, -52.108)},
    }},
    "up": {"up": UP, "places": {
        "LH": {"under": (0.367, -0.212, 2.473)},
        "RH": {"under": (0.297, -0.012, -24.16)},
        "LF": {"out": (0.102, -0.879, 15.51)},
        "RF": {"out": (0.056, -1.176, 49.422)},
    }},
}
