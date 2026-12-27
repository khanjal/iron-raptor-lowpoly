"""When each farm animal does what as it lies down ("down") and gets up ("up"): the plans farm_rest_moves.py works out the bodies from.

    knee    metres a front knee's joint is over the floor when it is knelt on
    out     how far the knees point outwards on the way (default 0.15)
    kneel   (x, y) metres from where each fore hoof lies asleep to where it lies while the animal kneels (0, 0: it does not move again)
    under   how far each hind hoof is brought under the body in its first step, as shares (sideways, along) of the way to where it will lie
    places  other places a hoof is set down flat, (x, y) metres from where it stands
    tuck    (forward, up) metres the udder moves for each radian the thighs swing forward: it keeps between them
    breath  metres the ribs rise asleep: the skin of the back rises about half of it
    seconds the length of the clip
    tracks  [(seconds, value), ...] of the body: shares from standing (0) to asleep (1) of
                sy, sz (shoulders, along and up; "knees": as high as the two knees carry them), hz (hips, up), roll (onto the hip), bend (the back),
                over (how the hind legs fold; as roll, if not given), neck, tail, tail2 (the root and the end), ears, udder;
            and, in degrees further down than that, nod (neck) and face (head)
    feet    each hoof's place at the start, then its changes: (from, to, "step", place, metres lifted), (from, to, "roll", place): over its edge without
            slipping, or (from, to, "ease", place): the hoof stays, the knee settles

The hips rest until a hind hoof is flat, and are down before the last one rolls over: a hoof lying on its side carries nothing. (A share a little over 1
keeps the haunch on the floor while the front comes up or the legs turn under it.)

What the plans follow: cattle, goats and sheep kneel in front, one knee after the other, walk the hind feet under, sink and roll onto the hip, and get up the
same way back, hind end first. A horse brings its hind feet under, goes down on its knees and then behind, and gets up front first: both fore hoofs set out
ahead, the chest pushed up until it sits, then the hind legs. A pig kneels and lowers its hind end, and gets up through a dog's sit.
"""

COW = {
    "breath": 0.0205,
    "knee": 0.0595,
    "out": 0.05,
    "tuck": (0.22, 0.55),
    "kneel": {"LF": (0, 0.12), "RF": (0, 0)},
    "under": {"LH": (0.4, 0.5), "RH": (0.5, 0.5)},
    "down": {
        "seconds": 4.4,
        "tracks": {
            "sy": [(0, 0), (0.4, 0), (1, 0), (2.6, 0.2), (3.5, 1)],
            "sz": [(0, 0), (0.25, 0), (1, 0.85), (1.6, "knees"), (2.6, "knees"), (3.5, 1)],
            "hz": [(0, 0), (0.5, 0), (1.4, 0.05), (2.9, 0.6), (3.5, 1.035), (3.75, 1.035), (4, 1)],
            "roll": [(1.6, 0), (3.6, 1)],
            "bend": [(2, 0), (3.6, 1)],
            "neck": [(3, 0), (4.3, 1)],
            "nod": [(0, 0), (0.5, 12), (1.2, 20), (2.6, 15), (3.6, 0)],
            "face": [(0, 0), (1.2, 10), (3.6, 0)],
            "tail": [(2.3, 0), (3.7, 1)],
            "tail2": [(1.5, 0), (3.3, 1)],
            "ears": [(3, 0), (4.2, 1)],
            "udder": [(1.8, 0), (3.1, 1)],
        },
        "feet": {
            "LF": ["stand", (0.45, 1, "step", "kneel", 0.05), (3.5, 3.95, "step", "asleep", 0.05)],
            "RF": ["stand", (1.02, 1.5, "step", "kneel", 0.025), (3.4, 3.9, "ease", "asleep")],
            "RH": ["stand", (1.5, 1.85, "step", "under", 0.07), (2.2, 2.55, "step", "flat", 0.07), (3.4, 4, "roll", "asleep")],
            "LH": ["stand", (1.85, 2.2, "step", "under", 0.07), (2.55, 2.9, "step", "flat", 0.07), (3.4, 4, "roll", "asleep")],
        },
    },
    "up": {
        "seconds": 5.1,
        "tracks": {
            "sy": [(0.8, 1), (1.8, 0.2), (3.6, 0), (5.1, 0)],
            "sz": [(0.8, 1), (1.8, "knees"), (3.7, "knees"), (4.8, 0)],
            "hz": [(0.3, 1), (0.55, 1.035), (0.8, 1.035), (1.7, 0.6), (3.1, 0)],
            "roll": [(0.8, 1), (2.6, 0)],
            "bend": [(0.8, 1), (2.4, 0)],
            "neck": [(0.3, 1), (1.4, 0)],
            "nod": [(0.8, 0), (1.6, 18), (3.4, 20), (4.8, 0)],
            "face": [(0.8, 0), (1.8, 10), (4.6, 0)],
            "tail": [(0.7, 1), (2.2, 0)],
            "tail2": [(1.2, 1), (2.8, 0)],
            "ears": [(0.3, 1), (1, 0)],
            "udder": [(1.1, 1), (2.4, 0)],
        },
        "feet": {
            "LF": ["asleep", (0.45, 0.9, "step", "kneel", 0.05), (3.75, 4.3, "step", "stand", 0.05)],
            "RF": ["asleep", (0.5, 0.9, "ease", "kneel"), (3.25, 3.75, "step", "stand", 0.05)],
            "RH": ["asleep", (0.28, 0.93, "roll", "flat"), (1.95, 2.3, "step", "under", 0.07), (2.65, 3, "step", "stand", 0.07)],
            "LH": ["asleep", (0.28, 0.93, "roll", "flat"), (1.6, 1.95, "step", "under", 0.07), (2.3, 2.65, "step", "stand", 0.07)],
        },
    },
}

HORSE = {
    "breath": 0.0185,
    "knee": 0.0385,
    "kneel": {"LF": (0, 0), "RF": (0, 0)},
    "under": {"LH": (0.4, 0.5), "RH": (0.5, 0.5)},
    "places": {"LF": {"ahead": (0.03, -0.2)}, "RF": {"ahead": (-0.03, -0.17)}},
    "down": {
        "seconds": 4.2,
        "tracks": {
            "sy": [(0, 0), (0.5, 0), (1.6, 0.35), (2.5, 0.6), (3.4, 1)],
            "sz": [(0, 0), (0.3, 0), (1.45, 0.655), (1.95, "knees"), (2.7, "knees"), (3.5, 1)],
            "hz": [(0, 0), (0.3, 0), (1.6, 0.18), (2.7, 0.62), (3.5, 1)],
            "roll": [(1.6, 0), (3.5, 1)],
            "bend": [(1.6, 0), (3.5, 1)],
            "neck": [(1.8, 0), (4.1, 1)],
            "nod": [(0, 0), (0.7, 15), (1.6, 25), (2.6, 20), (3.8, 0)],
            "face": [(0, 0), (0.7, 10), (3.6, 0)],
            "tail": [(2, 0), (3.6, 1)],
            "tail2": [(1.4, 0), (3.2, 1)],
            "ears": [(3, 0), (4.1, 1)],
        },
        "feet": {
            "LF": ["stand", (0.9, 1.42, "step", "kneel", 0.05), (2.85, 3.6, "ease", "asleep")],
            "RF": ["stand", (1.4, 1.85, "step", "kneel", 0.025), (2.85, 3.6, "ease", "asleep")],
            "RH": ["stand", (0.3, 0.65, "step", "under", 0.08), (1.95, 2.35, "step", "flat", 0.08), (3.1, 3.75, "roll", "asleep")],
            "LH": ["stand", (0.65, 1, "step", "under", 0.08), (2.35, 2.75, "step", "flat", 0.08), (3.1, 3.75, "roll", "asleep")],
        },
    },
    "up": {
        "seconds": 5.4,
        "tracks": {
            "sy": [(1.4, 1), (2.6, 0.55), (3.8, -0.2), (4.6, 0)],
            "over": [(3, 1), (4.1, 0)],
            "sz": [(0.9, 1), (1.4, 0.92), (2.75, 0.25), (3.7, 0.07), (4.8, 0.05), (5.4, 0)],
            "hz": [(1, 1), (1.3, 1.05), (1.6, 1.05), (2.5, 0.6), (3.3, 0.2), (4.1, 0)],
            "roll": [(1.4, 1), (3, 0)],
            "bend": [(1.2, 1), (2.8, 0)],
            "neck": [(0.3, 1), (1.4, 0)],
            "nod": [(1, 0), (1.7, -2), (2.8, 15), (3.6, 20), (5, 0)],
            "face": [(1, 0), (2.8, 8), (5, 0)],
            "tail": [(1.8, 1), (3.5, 0)],
            "tail2": [(2.2, 1), (3.9, 0)],
            "ears": [(0.3, 1), (1, 0)],
        },
        "feet": {
            "LF": ["asleep", (0.5, 1, "step", "ahead", 0.09), (4.3, 4.7, "step", "stand", 0.08)],
            "RF": ["asleep", (1.25, 1.8, "step", "ahead", 0.09), (4.7, 5.15, "step", "stand", 0.08)],
            "RH": ["asleep", (1, 1.65, "roll", "flat"), (3.25, 3.6, "step", "under", 0.08), (3.95, 4.25, "step", "stand", 0.08)],
            "LH": ["asleep", (1.15, 1.8, "roll", "flat"), (2.9, 3.25, "step", "under", 0.05), (3.6, 3.95, "step", "stand", 0.08)],
        },
    },
}

GOAT = {
    "breath": 0.0205,
    "knee": 0.031,
    "kneel": {"LF": (0, 0), "RF": (0, 0)},
    "under": {"LH": (0.4, 0.5), "RH": (0.5, 0.5)},
    "down": {
        "seconds": 3.8,
        "tracks": {
            "sy": [(0, 0), (0.4, 0), (1, 0.1), (2.2, 0.5), (3, 1)],
            "sz": [(0, 0), (0.2, 0), (0.87, 0.57), (1.27, "knees"), (2.2, "knees"), (3, 1)],
            "hz": [(0, 0), (0.5, 0), (1.2, 0.05), (2.5, 0.6), (3.1, 1)],
            "roll": [(1.4, 0), (3.1, 1)],
            "bend": [(1.7, 0), (3.1, 1)],
            "neck": [(2.6, 0), (3.7, 1)],
            "nod": [(0, 0), (0.5, 10), (1.1, 18), (2.2, 12), (3.1, 0)],
            "face": [(0, 0), (1.1, 10), (3.1, 0)],
            "tail": [(2, 0), (3.3, 1)],
            "tail2": [(2, 0), (3.3, 1)],
            "ears": [(2.6, 0), (3.6, 1)],
        },
        "feet": {
            "LF": ["stand", (0.4, 0.87, "step", "kneel", 0.03), (2.7, 3.3, "ease", "asleep")],
            "RF": ["stand", (0.87, 1.27, "step", "kneel", 0.015), (2.7, 3.3, "ease", "asleep")],
            "RH": ["stand", (1.3, 1.6, "step", "under", 0.045), (1.9, 2.2, "step", "flat", 0.045), (2.85, 3.45, "roll", "asleep")],
            "LH": ["stand", (1.6, 1.9, "step", "under", 0.045), (2.2, 2.5, "step", "flat", 0.045), (2.85, 3.45, "roll", "asleep")],
        },
    },
    "up": {
        "seconds": 4.9,
        "tracks": {
            "sy": [(0.7, 1), (1.7, 0.4), (3.4, 0.05), (4.8, 0)],
            "sz": [(0.7, 1), (1.7, "knees"), (3, "knees"), (4.55, 0)],
            "hz": [(0.7, 1), (1.5, 0.6), (3, 0)],
            "roll": [(0.7, 1), (2.5, 0)],
            "bend": [(0.7, 1), (2.2, 0)],
            "neck": [(0.3, 1), (1.3, 0)],
            "nod": [(0.7, 0), (1.5, 15), (3.2, 18), (4.5, 0)],
            "face": [(0.7, 0), (1.7, 10), (4.4, 0)],
            "tail": [(0.7, 1), (2, 0)],
            "tail2": [(0.7, 1), (2, 0)],
            "ears": [(0.3, 1), (1, 0)],
        },
        "feet": {
            "LF": ["asleep", (0.4, 0.8, "ease", "kneel"), (3.5, 4, "step", "stand", 0.03)],
            "RF": ["asleep", (0.4, 0.8, "ease", "kneel"), (3.05, 3.5, "step", "stand", 0.025)],
            "RH": ["asleep", (0.4, 1, "roll", "flat"), (1.8, 2.1, "step", "under", 0.045), (2.4, 2.7, "step", "stand", 0.045)],
            "LH": ["asleep", (0.4, 1, "roll", "flat"), (1.45, 1.8, "step", "under", 0.045), (2.1, 2.4, "step", "stand", 0.045)],
        },
    },
}


def _sheep(goat):
    """A sheep does as a goat does, with shorter legs under it (so its chest is on them sooner, and off them sooner) and a long tail, laid down slowly."""
    down, up = dict(goat["down"]), dict(goat["up"])
    lying = [(1, 0), (2.9, 1)]
    down["tracks"] = {**down["tracks"], "sz": [(0, 0), (0.2, 0), (0.87, 0.62), (1.35, "knees"), *down["tracks"]["sz"][4:]], "tail": lying, "tail2": lying}
    down["feet"] = {**down["feet"], **{foot: [*down["feet"][foot][:2], (2.8, 3.4, "ease", "asleep")] for foot in ("LF", "RF")}}
    up["tracks"] = {**up["tracks"], "sz": [(0.7, 1), (1.7, "knees"), (2.8, "knees"), (4.55, 0)]}
    return {**goat, "knee": 0.029, "down": down, "up": up}


PIG = {
    "breath": 0.0205,
    "knee": 0.055,
    "kneel": {"LF": (0, 0.09), "RF": (0, 0.09)},
    "under": {"LH": (0.5, 0.5), "RH": (0.5, 0.5)},
    "places": {"LF": {"ahead": (0.07, -0.1)}, "RF": {"ahead": (-0.02, -0.1)}},
    "down": {
        "seconds": 3.8,
        "tracks": {
            "sy": [(0, 0), (3.09, 1)],
            "sz": [(0, 0), (0.18, 0), (0.95, 0.66), (1.37, "knees"), (2.26, "knees"), (2.97, 1)],
            "hz": [(0, 0), (0.59, 0), (1.19, 0.05), (2.44, 0.6), (3.09, 1)],
            "roll": [(1.31, 0), (3.09, 1)],
            "bend": [(1.43, 0), (3.09, 1)],
            "neck": [(2.38, 0), (3.69, 1)],
            "nod": [(0, 0), (0.48, 4), (1.19, 8), (3.09, 0)],
            "face": [(0, 0), (1.19, 4), (3.09, 0)],
            "tail": [(1.43, 0), (3.21, 1)],
            "tail2": [(1.43, 0), (3.21, 1)],
            "ears": [(2.62, 0), (3.57, 1)],
        },
        "feet": {
            "LF": ["stand", (0.42, 0.93, "step", "kneel", 0.03), (2.4, 2.75, "step", "asleep", 0.03)],
            "RF": ["stand", (0.93, 1.37, "step", "kneel", 0.015), (2.6, 2.95, "step", "asleep", 0.03)],
            "RH": ["stand", (1.19, 1.51, "step", "under", 0.04), (1.83, 2.15, "step", "flat", 0.04), (2.85, 3.45, "roll", "asleep")],
            "LH": ["stand", (1.51, 1.83, "step", "under", 0.04), (2.15, 2.48, "step", "flat", 0.04), (2.85, 3.45, "roll", "asleep")],
        },
    },
    "up": {
        "seconds": 4.3,
        "tracks": {
            "sy": [(0.48, 1), (4.08, 0)],
            "sz": [(0.62, 1), (1.08, 0.75), (1.95, 0.15), (2.52, 0.07), (3.48, 0.05), (4.2, 0)],
            "hz": [(0.95, 1), (1.2, 1.04), (1.35, 1.04), (2, 0.68), (2.4, 0.5), (3.2, 0)],
            "over": [(2.16, 1), (3.24, 0)],
            "roll": [(0.72, 1), (2.16, 0)],
            "bend": [(0.72, 1), (2.16, 0)],
            "neck": [(0.24, 1), (1.08, 0)],
            "nod": [(0.72, 0), (1.92, 4), (2.88, 6), (4.08, 0)],
            "face": [(0.72, 0), (2.16, 4), (4.08, 0)],
            "tail": [(0.72, 1), (2.4, 0)],
            "tail2": [(0.72, 1), (2.4, 0)],
            "ears": [(0.24, 1), (0.96, 0)],
        },
        "feet": {
            "LF": ["asleep", (0.35, 0.8, "step", "ahead", 0.04), (3.24, 3.68, "step", "stand", 0.035)],
            "RF": ["asleep", (0.8, 1.3, "step", "ahead", 0.04), (3.68, 4.14, "step", "stand", 0.035)],
            "RH": ["asleep", (0.8, 1.4, "roll", "flat"), (2.4, 2.7, "step", "under", 0.04), (3, 3.3, "step", "stand", 0.04)],
            "LH": ["asleep", (0.8, 1.4, "roll", "flat"), (2.1, 2.4, "step", "under", 0.04), (2.7, 3, "step", "stand", 0.04)],
        },
    },
}

PLANS = {"cow": COW, "horse": HORSE, "goat": GOAT, "sheep": _sheep(GOAT), "pig": PIG}
