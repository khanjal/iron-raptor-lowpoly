"""Walk, Trot and Run for a dog, on the engine of clip_gallop.py (tools/build_site_assets.py adds them and leaves out the shared gaits of the same
names). The legs swing from shoulder and hip: the top of a hind leg stays put and the top of a front leg moves only a little.

Shares are of the leg's length and of the stride, as in clip_gallop.py. Ground speed = reach * leg * rate / duty.
"""

import functools
import math

import clip_gallop as gallop
import clips_wild

FEET = ("LF", "RF", "LH", "RH")


def _duty(share):
    return {foot: share for foot in FEET}


def _gait(params):
    return (functools.partial(clips_wild.bolt, params), gallop.seconds(params), 60, True)


CARRIAGE = {                     # a retriever: level back, head forward and steady, tail out behind with an easy swing
    "pole": {"Front": (0, 1, 0), "Hind": (0, -1, 0)},
    "splay": {"Front": 0.0, "Hind": 0.0},
    "heel": {"Front": 30.0, "Hind": 34.0},
    "slide": {"Front": 0.08, "Hind": 0.0},
    "stiff": {"Front": 0.6, "Hind": 0.0},
    "centre": {"Front": 0.02, "Hind": -0.04},
    "ears": 0.0,
}
WALK = dict(
    CARRIAGE,
    rate=1.875,
    touchdown={"LH": 0.0, "LF": 0.25, "RH": 0.5, "RF": 0.75},
    duty=_duty(0.60),
    reach={"Front": 0.81, "Hind": 0.81},
    width={"Front": -0.05, "Hind": 0.13},
    lift={"Front": 0.06, "Hind": 0.09},
    fold={"Front": 35.0, "Hind": 36.0},
    drop=0.09,
    bob=(0.0, 0.0, 0.0),
    bob2=(0.012, 0.30),
    sway=(2.0, 1.0),
    pitch=(0.0, 0.8, 0.30),
    flex=(0.0, 0.0, 0.0),
    neck=(8.0, 1.5, 0.35),
    head=(-6.0, 1.5, 0.85),
    tail=(-6.0, -2.0, -2.0),
    tail_wave=3.0,
)
TROT = dict(
    CARRIAGE,
    rate=3.0,
    touchdown={"LH": 0.0, "RF": 0.0, "RH": 0.5, "LF": 0.5},
    duty=_duty(0.46),
    reach={"Front": 0.83, "Hind": 0.83},
    width={"Front": -0.05, "Hind": 0.17},
    lift={"Front": 0.065, "Hind": 0.14},
    fold={"Front": 35.0, "Hind": 52.0},
    drop=0.09,
    bob=(0.0, 0.0, 0.0),
    bob2=(0.025, 0.48),
    sway=(1.5, 1.0),
    pitch=(0.0, 0.0, 0.0),
    flex=(0.0, 0.0, 0.0),
    neck=(10.0, 2.0, 0.10),
    head=(-8.0, 2.0, 0.60),
    tail=(-9.0, -4.0, -2.0),
    tail_wave=2.5,
)
RUN = dict(
    CARRIAGE,
    rate=3.0,
    touchdown={"LH": 0.0, "RH": 0.10, "RF": 0.40, "LF": 0.50},
    duty=_duty(0.20),
    reach={"Front": 0.82, "Hind": 0.82},
    centre={"Front": -0.08, "Hind": -0.01},
    width={"Front": -0.03, "Hind": 0.18},                # the hind paws swing outside the front ones
    gather={"Front": -0.02, "Hind": 0.10},
    lift={"Front": 0.11, "Hind": 0.22},
    fold={"Front": 50.0, "Hind": 62.0},
    slide={"Front": 0.18, "Hind": 0.0},
    stiff={"Front": 0.7, "Hind": 0.0},
    drop=0.09,
    bob=(0.02, 0.06, 0.88),
    pitch=(1.0, 6.0, 0.50),
    flex=(1.0, 8.0, 0.88),                               # the back hunches as the legs gather and stretches for the reach
    neck=(12.0, 5.0, 0.50),
    head=(-10.0, 5.0, 0.95),
    ears=-14.0,
    tail=(-12.0, -6.0, -4.0),
    tail_wave=2.0,
)

# ===== the other breeds: the retriever's gaits and what differs =====================================================

GAITS = (("Walk", WALK, 1.45), ("Trot", TROT, 1.45), ("Run", RUN, 1.3))     # (clip, the retriever's settings, the most a short leg steps up)
LEG = 48.0                               # cm: the retriever's leg; a shorter one steps faster, by the square root (a pendulum's swing)


def _rate(base, leg, most):
    """Strides a second for a leg of `leg` cm, rounded so that the loop is a whole number of 60ths of a second."""
    rate = base * min(most, math.sqrt(LEG / leg))
    return 60.0 / round(60.0 / rate)


def _both(base, factor=1.0, add=0.0):
    return {end: value * factor + add for end, value in base.items()}


def _breed(base, clip, rate, spec):
    """One gait of a breed: `spec` gives factors (reach, lift, fold, sway), added shares (width, drop, sink, roll) and added degrees (neck, head,
    tail; a tail entry is per clip)."""
    reach, lift, fold = (spec.get(k, 1.0) for k in ("reach", "lift", "fold"))
    neck, head = (spec.get(k, 0.0) for k in ("neck", "head"))
    tail = spec.get("tail", {}).get(clip, 0.0)
    yaw, roll = base.get("sway", (0.0, 0.0))
    return dict(
        base,
        rate=rate,
        reach=_both(base["reach"], reach),
        lift=_both(base["lift"], lift),
        fold=_both(base["fold"], fold),
        width=_both(base["width"], add=spec.get("width", 0.0)),
        drop=base["drop"] + spec.get("drop", 0.0),
        sway=(yaw * spec.get("sway", 1.0), roll + spec.get("roll", 0.0)),
        neck=(base["neck"][0] + neck, *base["neck"][1:]),
        head=(base["head"][0] + head, *base["head"][1:]),
        tail=tuple(up + tail for up in base["tail"]),
    )


def _dog(leg, **spec):
    """{clip: gait} of a dog with a leg of `leg` cm."""
    return {clip: _gait(_breed(base, clip, _rate(base["rate"], leg, most), spec)) for clip, base, most in GAITS}


_COLLIE = _dog(44.0, neck=12.0, head=-8.0, tail={"Walk": 16.0, "Trot": 20.0, "Run": 28.0})          # head low and forward, tail hanging clear of the legs
BREEDS = {                               # prepared, not built or looked at yet: a breed joins CLIPS when its GLB is made with it
    "dog_collie": _COLLIE,
    "dog_collie_merle": _COLLIE,
    "dog_collie_brindle": _COLLIE,
    "dog_husky": _dog(44.0),
    "dog_shepherd": _dog(51.0, neck=5.0, head=-3.0, tail={"Walk": 18.0, "Trot": 22.0, "Run": 32.0}),
    "dog_beagle": _dog(31.0, tail={"Walk": 6.0, "Trot": 6.0, "Run": 4.0}),
    "dog_bulldog": _dog(29.0, reach=0.82, lift=0.8, fold=0.7, width=0.04, roll=2.5, tail={"Walk": 6.0, "Trot": 6.0, "Run": 4.0}),
    "dog_dachshund": _dog(17.0, reach=0.82, lift=0.8, fold=0.7, sway=0.6),
    "dog_stray": _dog(39.0, neck=14.0, head=-6.0, tail={"Walk": -12.0, "Trot": -14.0, "Run": -14.0}),
}
CLIPS = {"dog_retriever": {clip: _gait(base) for clip, base, _ in GAITS}}


def add(key, rig):
    """Key the dog's own gaits (a dog with none is left as it was)."""
    clips_wild.add(key, rig, CLIPS)
