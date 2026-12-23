"""What stands under and before a mobile home (mobile_building.py): the skirt with its vents and loose panel, the hitch and wheels seen
behind it, and the open steps.

Parts (size in m):
  skirt       sheet 0.03 with a foot rail, a top rail and ribs 0.6 apart, 0.02 in from the wall's face
  vents       0.40 x 0.20 grilles in the skirt
  SkirtPanel  1.20 x 0.70, hinged along its foot, falls flat outwards
  hitch       two rails from the beams to a coupler, under the kitchen end
  axles       two, each with two wheels of 0.34 radius and springs up to the beams
  steps       four open treads of 0.28 going and risers of floor / 5, on two stringers (wood) or side plates (metal), after a landing on four
              legs; pipe or wood rails
"""

import math

from mathutils import Vector

import big_parts as bp
import house_caps as hc
import house_parts as hp

HALF = 0.1                   # half of the outside wall
SKIRT = (-0.05, -0.02)       # the sheet, outwards from the wall's face
RAIL = (-0.055, -0.014)
RIB = (-0.022, -0.012)
RIB_SPACE = 0.6
VENT = (0.4, 0.24, 0.44)     # a vent's width, foot and head
PANEL_W = 1.2
WHEEL = 0.34                 # a wheel's radius
TRACK = 1.44                 # a wheel from the home's middle
AXLE = 0.75                  # from one axle to the next
LANDING = 0.9
GOING = 0.28
TREADS = 4
STEP_HALF = 0.88             # half the width of a flight
RAIL_H = 0.9
TOP_POST = 0.25              # a deck's front posts stand this far behind its edge (house_porch.py)
FRONT_BACK = ("front", "back")
K_SKIRT, K_VENT, K_HARDWARE, K_PIPE, K_STEP, METAL = "skirt", "vent", "hardware", "pipe", "step", "metal"


def strip(home, soup, side, b, z, colour, gaps=()):
    """A strip along one side of the home at b out from the wall's face; the front's and back's take the corners."""
    end = b[1] if side in FRONT_BACK else b[0]
    for u0, u1 in bp.stretches(-HALF - end, home.length(side) + HALF + end, list(gaps)):
        home.face(side).box(soup, (u0, u1), b, z, colour)


def skirt(home, under, panel_at):
    """The skirt from the ground to `under`, its vents and the loose panel at x = panel_at in the back."""
    colour = home.colours[K_SKIRT]
    opening = (panel_at - PANEL_W / 2, panel_at + PANEL_W / 2)
    for side in ("front", "back", "west", "east"):
        gaps = [opening] if side == "back" else []
        for b, z in ((SKIRT, (-0.01, under + 0.005)), (RAIL, (-0.012, 0.06)), (RAIL, (under - 0.06, under + 0.002))):
            strip(home, home.root, side, b, z, colour, gaps)
        _ribs(home, side, under, gaps + [(u - VENT[0] / 2, u + VENT[0] / 2) for u in home.plan["vents"].get(side, [])])
        for u in home.plan["vents"].get(side, []):
            _vent(home, side, u)
    _panel(home, panel_at, under)


def _ribs(home, side, under, gaps):
    count = int(home.length(side) / RIB_SPACE)
    for i in range(count + 1):
        a = i * home.length(side) / count
        if not any(u0 - 0.03 < a < u1 + 0.03 for u0, u1 in gaps):
            home.face(side).box(home.root, (a - 0.015, a + 0.015), RIB, (0.05, under - 0.055), home.colours[K_SKIRT])


def _vent(home, side, u):
    width, low, high = VENT
    face = home.face(side)
    face.box(home.root, (u - width / 2, u + width / 2), (-0.024, -0.008), (low, high), home.colours[K_VENT])
    for i in range(4):
        z = low + 0.025 + i * 0.045
        face.box(home.root, (u - width / 2 + 0.03, u + width / 2 - 0.03), (-0.01, -0.003), (z, z + 0.015), home.colours[K_HARDWARE])


def _panel(home, u, under):
    """The loose panel in the back skirt."""
    face = home.face("back")
    half = PANEL_W / 2 - 0.004
    leaf = home.part_soup(home.role("SkirtPanel"), (*face.point(u, RIB[1]), 0.0), "hinge", "x", -90.0, 0)
    face.box(leaf, (u - half, u + half), SKIRT, (0.003, under - 0.003), home.colours[K_SKIRT])
    for a in (u - half + 0.02, u, u + half - 0.02):
        face.box(leaf, (a - 0.015, a + 0.015), RIB, (0.03, under - 0.03), home.colours[K_HARDWARE])


def hitch(home, under):
    """The drawbar slid in under the kitchen end: two rails from the beams to a coupler. under = the beams' underside."""
    middle, colour = home.depth / 2, home.colours["chassis"]
    for side in (-1, 1):
        hc.bar(home.root, (1.6, middle + side * 1.22, under - 0.035), (0.16, middle + side * 0.03, under - 0.035), colour, 0.08)
    home.root.box((0.02, 0.2), (middle - 0.07, middle + 0.07), (under - 0.1, under + 0.01), colour)


def wheels(home, under, at):
    """Two axles with their wheels, the first at x = at, hung under the beams."""
    middle = home.depth / 2
    for x in (at, at + AXLE):
        home.root.box((x - 0.03, x + 0.03), (middle - TRACK + 0.02, middle + TRACK - 0.02), (WHEEL - 0.03, WHEEL + 0.03), home.colours["chassis"])
        for side in (-1, 1):
            y = middle + side * 1.22
            home.root.box((x - 0.05, x + 0.05), (y - 0.04, y + 0.04), (WHEEL, under + 0.002), home.colours["chassis"])
            _wheel(home, x, middle + side * TRACK)


def _wheel(home, x, y):
    for radius, half, colour in ((WHEEL, 0.1, "tyre"), (WHEEL * 0.5, 0.108, "hub")):
        ring = [(x + radius * math.cos(math.tau * i / 12), WHEEL + radius * math.sin(math.tau * i / 12)) for i in range(12)]
        hp.prism_y(home.root, ring, (y - half, y + half), home.colours[colour])


def deck_handrails(root, loc, back, colour):
    """Two rails at each side of a flight off a deck, from the deck's posts `back` behind its edge, level to the edge, then down to a post at the
    foot. loc as for Steps."""
    foot, low = GOING * TREADS - 0.1, -loc.floor * TREADS / (TREADS + 1)
    for a in (-STEP_HALF + 0.03, STEP_HALF - 0.03):
        loc.box(root, (a - 0.035, a + 0.035), (foot - 0.035, foot + 0.035), (-loc.floor - 0.01, low + RAIL_H + 0.03), colour)
        for top in (RAIL_H - 0.005, RAIL_H - 0.42):
            for (b0, t0), (b1, t1) in (((-back, 0.0), (0.0, 0.0)), ((0.0, 0.0), (foot, low))):
                section = [(b0, t0 + top - 0.05), (b1, t1 + top - 0.05), (b1, t1 + top), (b0, t0 + top)]
                hp.solid(root, [[loc.at(a + s, b, z) for b, z in section] for s in (-0.025, 0.025)], colour)


class Steps:
    """A flight before a door: loc.floor the floor it leads up to, a from its middle, b outwards from where it starts; landing = its depth,
    0 for a flight off a deck."""

    def __init__(self, home, loc, kind, landing):
        self.home, self.loc, self.kind, self.landing = home, loc, kind, landing
        self.rise = loc.floor / (TREADS + 1)
        self.colour = home.colours[K_STEP]

    def build(self, rails):
        self._sides()
        self._treads()
        if self.landing:
            self._landing()
        if rails:
            self._rails()

    def _sides(self):
        """The two stringers or side plates."""
        start, slope, floor = self.landing - 0.03, self.rise / GOING, self.loc.floor
        reach = start + TREADS * GOING + 0.07
        deep, half = (0.14, 0.012) if self.kind == METAL else (0.25, 0.025)
        section = [(start, -0.02), (reach, -0.02 - slope * (reach - start)), (reach, -floor), (start + (floor - deep) / slope, -floor),
                   (start, -deep)]
        for a in (-STEP_HALF + 0.035, STEP_HALF - 0.035):
            hp.solid(self.home.root, [[self.loc.at(a + s, b, z) for b, z in section] for s in (-half, half)], self.colour)

    def _treads(self):
        half = STEP_HALF - 0.04
        for k in range(1, TREADS + 1):
            top, b = -self.rise * k, self.landing + GOING * (k - 1)
            if self.kind == METAL:
                for b0, b1 in ((0.0, 0.125), (0.165, 0.29)):
                    self.loc.box(self.home.root, (-half, half), (b + b0, b + b1), (top - 0.03, top), self.colour)
                # a dark strip just under the gap: a foot narrower than the gap's columns must not fall through (tests/walk.py)
                self.loc.box(self.home.root, (0.002 - half, half - 0.002), (b + 0.12, b + 0.17), (top - 0.012, top - 0.006), self.home.colours["iron"])
            else:
                self.loc.box(self.home.root, (-half, half), (b, b + 0.29), (top - 0.055, top), self.colour)

    def _landing(self):
        root, floor = self.home.root, self.loc.floor
        self.loc.box(root, (-STEP_HALF, STEP_HALF), (-hp.SINK, self.landing), (-0.07, -0.004), self.colour)
        for a in (-STEP_HALF + 0.06, STEP_HALF - 0.06):
            for b in (0.07, self.landing - 0.06):
                self.loc.box(root, (a - 0.035, a + 0.035), (b - 0.035, b + 0.035), (-floor - 0.01, -0.06), self.colour)

    def _rails(self):
        colour = self.home.colours[K_PIPE if self.kind == METAL else K_STEP]
        foot = self.landing + GOING * TREADS - 0.1
        low = -self.rise * TREADS
        for a in (-STEP_HALF + 0.03, STEP_HALF - 0.03):
            posts = ((0.07, -0.05, 0.0), (self.landing - 0.04, -0.05, 0.0), (foot, -self.loc.floor, low))
            for b, z, level in posts:
                self.loc.box(self.home.root, (a - 0.025, a + 0.025), (b - 0.025, b + 0.025), (z, level + RAIL_H), colour)
            for drop in (0.0, 0.42):
                for (b0, _, t0), (b1, _, t1) in zip(posts, posts[1:]):
                    ends = [Vector(self.loc.at(a, b, t + RAIL_H - drop - 0.02)) for b, t in ((b0, t0), (b1, t1))]
                    hc.bar(self.home.root, *ends, colour, 0.04)
