"""The lamps a game switches on: each lamp node is a part with no travel, modelled unlit, and every lamp on it has a light marker."""

from contextlib import contextmanager

LAMP_PART = "lamp"                               # the kind of such a part: nothing to open


@contextmanager
def node(p, side, pivot):
    """What is built inside becomes the node Light_<side> (L the driver's, R the other, C the middle)."""
    with p.part(f"Light_{side}", pivot=pivot, kind=LAMP_PART, axis="x", limit=0.0):
        yield


def marker(p, where, side, pos, colour, reach, strength, aim=None, angle=None, **extra):
    """A light at one lamp of the node Light_<side>. With an aim it is a spot that lights only what is in front of the lamp."""
    info = {"colour": colour, "range": reach, "intensity": strength, "flicker": False, "when": "on", "shape": "point",
            "part": f"Light_{side}"}
    if aim:
        info.update(shape="spot", aim=list(aim), angle=angle)
    p.emit("light", f"{where}_{side}", pos=pos, **info, **extra)
