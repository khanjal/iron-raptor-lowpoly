"""Old downtown casinos of Las Vegas at a real corner: three low fronts covered in bulbs and a hotel behind them, as shells for the view from a window.

Run:  blender --python art/scripts/vegas_downtown.py
What each stands for and what was changed is in docs/assets/briefs/las-vegas-corners.md. No real name or sign text, only plain words.
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import facade_kit as kit
from facade_kit import AMBER, GLOW_RED, GOLD, ROOF, WARM, Block, bays, rect
from landmark_kit import NEAR, columns, disc, doorway, dotted, even

PIECES, piece = lib.registry()
WHITE, VIOLET, CYAN, NAVY = "enamel_white", "glow_violet", "glow_cyan", "navy"
RUST, FRAME = "rust_dark", "metal_dark"


def sunburst(side, colours, u, v, r, n, out):
    """Rays that fan out over a door from a half disc."""
    for k in range(n):
        a, b = pi * (k + 0.15) / n, pi * (k + 0.85) / n
        side.face(colours[k % len(colours)], [(u + cos(a) * r * 0.25, v + sin(a) * r * 0.25, out), (u + cos(a) * r, v + sin(a) * r, out),
                                              (u + cos(b) * r, v + sin(b) * r, out), (u + cos(b) * r * 0.25, v + sin(b) * r * 0.25, out)])
    disc(side, WARM, u, v, r * 0.2, out, 12)


def bulbs(side, across, v, n, out, colour=WARM, size=0.26):
    """A row of light bulbs, drawn as small squares on a surface."""
    for a, b in bays(*across, n, size):
        side.quad(colour, (a, b), (v, v + size), out)


def bowed(half, front, back, reach, n=8):
    """A footprint whose front swells out by `reach` in the middle."""
    bow = [(-half + 2 * half * k / n, front - reach * sin(pi * k / n)) for k in range(n + 1)]
    return [*bow, (half, back), (-half, back)]


def lit_canopy(p, plan, colour, z, tall, rows, per_metre=1.6):
    """A canopy on the plan of `bowed` with rows of bulbs along its edge and a lit ceiling."""
    roof = Block(p, plan)
    for side in roof.sides:
        side.wall(colour, z, z + tall)
        if side.n.y > 0.5 or side.wide < 0.5:
            continue
        for k in range(rows):
            bulbs(side, (0.2, side.wide - 0.2), z + 0.2 + (tall - 0.5) * k / max(1, rows - 1), max(2, round(side.wide * per_metre)), 0.05, WARM if k % 2 else AMBER)
    roof.lid(colour, z + tall)
    roof.lid(WARM, z, up=False)


def street_doors(front, wall, high, n, doors):
    """A glazed street front: n wide panes, with a pair of gold doors in the bays listed."""
    share = (front.wide - 1.0) / n
    spans = [(0.5 + share * (k + 0.5), share * 0.9, high) for k in doors]
    dotted(front, wall, (0.0, high), columns(front, n, 0.86, 0.5), [(0.3, high - 0.5)], 0.05, spans)
    for u, _, _ in spans:
        doorway(front, u, share * 0.8, high - 0.4, GOLD, 2, 0.2, gap=0.05)


def plain_hall(p, size, wall, high):
    """The hall behind a casino front: three plain walls and a flat roof with coolers. Returns its front."""
    body = Block(p, rect(*size))
    for side in body.sides[1:]:
        side.wall(wall, 0.0, high)
    body.sides[0].wall(wall, 4.2, high)
    body.parapet(wall, high - 0.8, 0.8, ROOF, cap=GOLD)
    for x in (-size[0] / 4, size[0] / 4):
        kit.cooler(p, (x, size[1] / 5), high - 0.8, (3.4, 5.0, 2.0))
    return body.sides[0]


@piece("GoldRushCasino")
def gold_rush_casino():
    """A low casino with a gold front that swells out over the sidewalk: rows of bulbs, upright gold ribs and the word CASINO in lights."""
    p = lib.Prop("GB_GoldRushCasino_01")
    front = plain_hall(p, (30.0, 21.5, 0.0, 1.75), RUST, 14.0)
    street_doors(front, FRAME, 4.2, 7, (1, 3, 5))
    lit_canopy(p, bowed(14.9, -9.0, -8.9, 3.4), GOLD, 4.2, 1.9, 4)
    for k, (a, b) in enumerate(bays(0.4, 29.6, 21, 0.5)):
        rise = 12.6 - abs(k - 10) * 0.16
        front.slab(GOLD, (a, b), (6.0, rise), 0.35, 0.0, "lrtb")
        bulbs(front, (a, b), rise - 0.5, 1, 0.42)
    front.slab(RUST, (6.0, 24.0), (7.4, 11.2), 0.7)
    for v in (7.55, 10.75):
        bulbs(front, (6.2, 23.8), v, 28, 0.76)
    kit.word(front, WARM, "CASINO", 10.1, 8.2, 2.2, 0.95, 0.7)
    return p


@piece("RedTubeCasino")
def red_tube_casino():
    """A red casino front with level tubes of light that turn into one upright sign, over a deep curved canopy."""
    p = lib.Prop("GB_RedTubeCasino_01")
    front = plain_hall(p, (30.0, 22.0, 0.0, 1.5), "fabric_red", 18.0)
    street_doors(front, FRAME, 4.2, 7, (2, 4))
    lit_canopy(p, bowed(14.9, -9.5, -9.4, 2.9), "fabric_red", 4.2, 1.6, 3)
    for k in range(9):
        v = 7.2 + 1.2 * k
        front.slab((GLOW_RED, AMBER, VIOLET)[k % 3], (0.4, 20.8), (v, v + 0.22), 0.3, 0.0)
    front.box(GOLD, (21.2, 26.2), (6.2, 20.0), 1.5, -0.6)
    front.slab(NAVY, (21.6, 25.8), (6.6, 19.6), 1.62, 1.5)
    kit.word(front, WARM, "SLOTS", 22.6, 16.6, 2.1, 1.9, 1.62, upright=True)
    for u in (21.25, 25.9):
        for k in range(14):
            bulbs(front, (u, u + 0.26), 6.6 + 0.95 * k, 1, 1.56)
    return p


@piece("SunburstCasino")
def sunburst_casino():
    """A teal casino front with a great half sun of lit rays over its doors and two rows of bulbs along the top."""
    p = lib.Prop("GB_SunburstCasino_01")
    front = plain_hall(p, (30.0, 22.5, 0.0, 1.25), "trailer_teal", 16.0)
    street_doors(front, FRAME, 4.2, 7, (2, 3, 4))
    lit_canopy(p, bowed(14.9, -10.0, -9.9, 2.4), WHITE, 4.2, 1.5, 3)
    sunburst(front, (AMBER, GOLD, WARM), 15.0, 6.0, 8.6, 15, 0.06)
    for v in (14.9, 15.4):
        bulbs(front, (0.4, 29.6), v, 42, 0.06)
    for u in (2.6, 27.4):
        front.slab(CYAN, (u - 0.25, u + 0.25), (6.2, 14.2), 0.3)
        front.slab(CYAN, (u - 1.15, u - 0.85), (6.2, 12.6), 0.3)
        front.slab(CYAN, (u + 0.85, u + 1.15), (6.2, 12.6), 0.3)
    return p


@piece("DowntownHotel")
def downtown_hotel():
    """A plain downtown hotel tower of the 1970s: a narrow slab with gold piers, rows of small windows, a lit band at the top and a canopy of bulbs."""
    p = lib.Prop("GB_DowntownHotel_01")
    low, top, wall = 8.0, 74.0, "stucco"
    tower = Block(p, rect(40.0, 18.0))
    for side in tower.sides:
        long = side.wide > 30
        cols = columns(side, 9 if long else 3, 0.56, 1.2)
        dotted(side, wall, (low, top), cols, even(low + 1.0, top - 1.0, 18, 0.5), NEAR)
        for (_, a), (b, _) in zip(cols, cols[1:]):
            side.slab(GOLD, ((a + b) / 2 - 0.4, (a + b) / 2 + 0.4), (low, top), 0.5, 0.0, "lrtb")
        side.wall(RUST, top, 80.0)
        for v in (top + 0.5, 79.2):
            bulbs(side, (0.5, side.wide - 0.5), v, round(side.wide), NEAR, size=0.4)
    kit.word(tower.sides[0], WARM, "HOTEL", 13.6, top + 1.4, 3.6, 0.5, 0.0)
    tower.parapet(RUST, 79.0, 1.0, ROOF, cap=GOLD)
    kit.hut(p, wall, (-6.0, -4.0, 78.9), (6.0, 4.0, 83.0))
    foot = Block(p, rect(40.0, 18.4))
    street_doors(foot.sides[0], FRAME, 4.6, 9, (3, 5))
    foot.sides[0].wall(RUST, 4.6, low)
    for side in foot.sides[1:]:
        side.wall(RUST, 0.0, low)
    foot.lid(GOLD, low)
    lit_canopy(p, bowed(19.0, -9.2, -9.1, 3.0), GOLD, 4.6, 1.8, 4, 1.3)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "City")
