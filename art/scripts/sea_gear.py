"""Fishing gear on the shore (metres), still: glass, cork and plastic floats, a lobster pot and a wire crab trap, and the shapes
they share with the other shore things (turned solids, rings, bars). Sizes and details are in docs/assets/briefs/sea-life.md."""

from math import cos, pi, sin

import sea_forms as F
import sea_shapes as S
import sea_shells

V, TAU = S.V, 2 * pi

ROPE, ROPE_DARK = "straw", "tan"
WOOD, WOOD_DARK, WIRE, BAIT = "wood_grey", "wood_dark", "metal_galv", "food_orange"
CORK, CORK_DARK = "tan", "fabric_brown"


def turned(profile, n, colour, axis="Z", centre=(0, 0, 0), loop=False):
    """The faces of a solid turned about an axis. profile: (radius, along) from one end to the other, or round a closed section when `loop`
    (a ring with a hole). colour(k) paints the stretch after point k."""
    at = V(centre)

    def point(k, j):
        r, h = profile[k]
        a = TAU * (j + .5) / n
        x, y = r * cos(a), r * sin(a)
        return at + {"Z": V((x, y, h)), "X": V((h, x, y)), "Y": V((y, h, x))}[axis]

    last = len(profile) if loop else len(profile) - 1
    return [(colour(k), [point(k, j), point(k, (j + 1) % n), point((k + 1) % len(profile), (j + 1) % n), point((k + 1) % len(profile), j)])
            for k in range(last) for j in range(n)]


def solid(sea, name, faces, on=S.BODY, skin=None):
    sea.add(S.make_shell(name, faces, S.BODY, "" if name == S.BODY else on), skin)


def bar(sea, name, path, radius, colour, sides=3, on=S.BODY):
    """A rope, wire or lath along the path."""
    radii = radius if isinstance(radius, tuple) else (radius,) * len(path)
    sea.add(sea_shells.tube(name, [V(p) for p in path], radii, (colour,), sides, "" if name == S.BODY else on))


def hoop(sea, name, centre, radius, thick, colour, axis="Z", n=12):
    """A closed ring of round section."""
    profile = [(radius + thick * cos(TAU * k / 5), thick * sin(TAU * k / 5)) for k in range(5)]
    solid(sea, name, turned(profile, n, lambda k: colour, axis, centre, loop=True))


def block(sea, name, low, high, colour):
    """A box between two corners."""
    (x0, y0, z0), (x1, y1, z1) = low, high
    rows = [[V((x0, y0, z)), V((x1, y0, z)), V((x1, y1, z)), V((x0, y1, z))] for z in (z0, z1)]
    sea.add(S.loft(name, rows, lambda i, j: colour, on="" if name == S.BODY else S.BODY))


# ----------------------------------------------------------------------------------------------------------------------
# Floats
# ----------------------------------------------------------------------------------------------------------------------
BALL = .10
BALL_MID = V((0, 0, BALL + .006))


def _on_ball(polar, turn, out=.002):
    r = BALL + out
    return BALL_MID + V((r * sin(polar) * cos(turn), r * sin(polar) * sin(turn), -r * cos(polar)))


def glass_float(ident):
    """A green glass ball in a net of crossing ropes, with a loop to tie it by."""
    sea = S.Sea(ident, 2 * BALL)
    sea.centred = True
    profile = [(BALL * sin(pi * k / 10), -BALL * cos(pi * k / 10)) for k in range(11)]
    solid(sea, S.BODY, turned(profile, 16, lambda k: "clear_green", "Z", BALL_MID))
    low, high, steps = .14 * pi, .86 * pi, 9
    for rope in range(6):
        for way in (1, -1):
            turns = [TAU * rope / 6 + way * .5 * pi * i / steps for i in range(steps + 1)]
            bar(sea, f"rope{rope}{'a' if way > 0 else 'b'}", [_on_ball(low + (high - low) * i / steps, t) for i, t in enumerate(turns)], .0034, ROPE)
    for name, polar in (("foot", low), ("crown", high)):
        hoop(sea, f"ring_{name}", _on_ball(polar, 0) * 0 + V((0, 0, BALL_MID.z - (BALL + .002) * cos(polar))), (BALL + .002) * sin(polar), .0045, ROPE_DARK)
    top = BALL_MID.z + BALL
    crown = BALL_MID.z - (BALL + .002) * cos(high)
    rim = (BALL + .002) * sin(high)
    for k in range(3):
        a = TAU * k / 6
        ends = V((cos(a) * rim, sin(a) * rim, crown))
        bar(sea, f"tie{k}", (ends, V((0, 0, top + .008)), V((-ends.x, -ends.y, crown))), .0034, ROPE)
    hoop(sea, "loop", (0, 0, top + .030), .022, .0045, ROPE_DARK, "Y")
    return sea


# the rope through the cork's middle, bending gently down to the sand at both ends
CORK_ROPE = ((-.150, -.032, .010), (-.124, -.018, .012), (-.100, -.008, .022), (-.080, -.002, .038), (-.060, 0, .048), (.060, 0, .048),
             (.080, .002, .038), (.100, .009, .022), (.124, .022, .012), (.150, .040, .010))


def cork_float(ident):
    """A barrel of cork on its side with a rope through the hole."""
    sea = S.Sea(ident, .11)
    sea.centred = True
    profile = [(.012, -.050), (.034, -.050), (.045, -.028), (.048, 0.0), (.045, .028), (.034, .050), (.012, .050)]
    solid(sea, S.BODY, turned(profile, 14, lambda k: CORK_DARK if k in (0, 2, 6) else CORK, "X", (0, 0, .048), loop=True))
    bar(sea, "rope", CORK_ROPE, .010, ROPE, 6)
    for name, x in (("knot_a", -.058), ("knot_b", .058)):
        sea.add(F.ball(name, V((x, 0, .048)), .017, ROPE_DARK, S.BODY, 8))            # wider than the hole
    return sea


def _buoy_colour(k):
    if k == 4:
        return "label_white"
    return BAIT if k < 8 else "metal_dark"


def plastic_float(ident):
    """A long orange buoy on its side, a white band round it and an eye at one end."""
    sea = S.Sea(ident, .30)
    sea.centred = True
    profile = [(0, -.130), (.036, -.120), (.058, -.090), (.065, -.035), (.065, .015), (.065, .040), (.058, .090), (.036, .118), (.018, .128),
               (.018, .142), (0, .142)]
    solid(sea, S.BODY, turned(profile, 14, _buoy_colour, "X", (0, 0, .065)))
    hoop(sea, "eye", (.160, 0, .065), .020, .0055, "metal_dark", "Y")
    bar(sea, "cord", ((.176, 0, .058), (.200, .010, .030), (.215, .035, .007), (.190, .070, .007), (.150, .085, .007)), .0065, ROPE, 5, "eye")
    return sea


# ----------------------------------------------------------------------------------------------------------------------
# Lobster pot: wooden laths over three hoops, netted ends, a funnel in one
# ----------------------------------------------------------------------------------------------------------------------
POT_LONG, POT_WIDE, POT_HIGH, POT_FLOOR = .37, .25, .34, .050


def _arch(x, a):
    return V((x, POT_WIDE * cos(a), POT_FLOOR + POT_HIGH * sin(a)))


def _pot_frame(sea):
    for side in (1, -1):
        block(sea, S.BODY if side > 0 else "runner_front", (-POT_LONG - .025, side * POT_WIDE - .025, 0), (POT_LONG + .025, side * POT_WIDE + .025, .032),
              WOOD_DARK)
    for i, x in enumerate((-.34, -.17, 0.0, .17, .34)):
        block(sea, f"floor{i}", (x - .050, -POT_WIDE - .02, .026), (x + .050, POT_WIDE + .02, POT_FLOOR), WOOD)
    for i, x in enumerate((-POT_LONG, 0.0, POT_LONG)):
        bar(sea, f"hoop{i}", [_arch(x, pi * k / 10) for k in range(11)], .013, WOOD_DARK, 4)
    for i, degrees in enumerate((12, 38, 64, 90, 116, 142, 168)):
        a = pi * degrees / 180
        out = V((0, cos(a) * .014, sin(a) * .014))
        bar(sea, f"lath{i}", [_arch(x, a) + out for x in (-POT_LONG - .025, 0.0, POT_LONG + .025)], .011, WOOD, 4, "hoop1")


def _pot_nets(sea):
    """The far end netted across; the near end a funnel of cords in to a small ring."""
    for i in range(1, 5):
        a = pi * i / 10
        bar(sea, f"end_level{i}", (_arch(POT_LONG, a), _arch(POT_LONG, pi - a)), .0045, ROPE, 3, "hoop2")
        y = POT_WIDE * cos(pi * i / 5)
        bar(sea, f"end_up{i}", ((POT_LONG, y, .040), _arch(POT_LONG, pi * i / 5)), .0045, ROPE, 3, "hoop2")
    mouth = V((-POT_LONG + .20, 0, POT_FLOOR + .165))
    ring = 12
    for k in range(ring):
        a = TAU * k / ring
        inner = mouth + V((0, .085 * cos(a), .085 * sin(a)))
        outer = _arch(-POT_LONG, a) if 0 <= a <= pi else V((-POT_LONG, POT_WIDE * cos(a), .040))
        bar(sea, f"funnel{k}", (outer, outer.lerp(inner, .5) + V((0, 0, -.012)), inner), .0045, ROPE, 3, "hoop0")
    hoop(sea, "mouth", mouth, .085, .008, ROPE_DARK, "X")
    bar(sea, "sill", ((-POT_LONG, -POT_WIDE, .042), (-POT_LONG, POT_WIDE, .042)), .006, ROPE, 3, "hoop0")


def lobster_pot(ident):
    sea = S.Sea(ident, .80)
    sea.centred = True
    _pot_frame(sea)
    _pot_nets(sea)
    bar(sea, "bait_cord", ((.10, 0, POT_FLOOR + POT_HIGH + .012), (.10, 0, .17)), .004, ROPE, 3, "lath3")
    sea.add(F.ball("bait", V((.10, 0, .14)), .045, BAIT, "bait_cord"))
    return sea


# ----------------------------------------------------------------------------------------------------------------------
# Crab trap: a square wire cage with a way in at two sides and a bait box in the middle
# ----------------------------------------------------------------------------------------------------------------------
TRAP, TRAP_HIGH, GRID = .30, .28, 6
DOOR_HALF, DOOR_LOW, DOOR_TOP = .14, .030, .170


def _wire(sea, name, a, b, radius):
    """A square wire a hair longer than a to b, so that wires meeting at a corner lap instead of sharing it."""
    a, b = V(a), V(b)
    past = (b - a).normalized() * radius * .3
    bar(sea, name, (a - past, b + past), radius, WIRE, 4)


def _trap_frame(sea):
    corners = ((-TRAP, -TRAP), (TRAP, -TRAP), (TRAP, TRAP), (-TRAP, TRAP))
    for level, z in enumerate((.008, TRAP_HIGH)):
        for i, (a, b) in enumerate(zip(corners, corners[1:] + corners[:1])):
            name = S.BODY if level == 0 and i == 0 else f"edge{level}_{i}"
            _wire(sea, name, (a[0], a[1], z), (b[0], b[1], z), .008)
    for i, (x, y) in enumerate(corners):
        _wire(sea, f"post{i}", (x, y, .008), (x, y, TRAP_HIGH), .008)


def _trap_mesh(sea):
    for i in range(1, GRID):
        at = -TRAP + 2 * TRAP * i / GRID
        for level, z in enumerate((.008, TRAP_HIGH)):
            bar(sea, f"deck_x{level}_{i}", ((at, -TRAP, z), (at, TRAP, z)), .0038, WIRE)
            bar(sea, f"deck_y{level}_{i}", ((-TRAP, at, z + .004), (TRAP, at, z + .004)), .0038, WIRE)
        for side in (-1, 1):
            bar(sea, f"wall_y{side + 1}_{i}", ((at, side * TRAP, .008), (at, side * TRAP, TRAP_HIGH)), .0038, WIRE)
            low = DOOR_TOP if abs(at) < DOOR_HALF + .01 else .008
            bar(sea, f"wall_x{side + 1}_{i}", ((side * TRAP, at, low), (side * TRAP, at, TRAP_HIGH)), .0038, WIRE)
    for side in (-1, 1):
        for i, z in enumerate((.10, .19)):
            bar(sea, f"band_y{side + 1}_{i}", ((-TRAP, side * TRAP, z), (TRAP, side * TRAP, z)), .0038, WIRE)
        bar(sea, f"band_x{side + 1}", ((side * TRAP, -TRAP, .215), (side * TRAP, TRAP, .215)), .0038, WIRE)


def _trap_door(sea, side):
    """A way in that narrows inwards and upwards."""
    outer = [(side * TRAP, y, z) for y, z in ((-DOOR_HALF, DOOR_LOW), (DOOR_HALF, DOOR_LOW), (DOOR_HALF, DOOR_TOP), (-DOOR_HALF, DOOR_TOP))]
    inner = [(side * (TRAP - .14), y, z) for y, z in ((-.075, .085), (.075, .085), (.075, .155), (-.075, .155))]
    for name, loop in (("sill", outer), ("throat", inner)):
        for i, (a, b) in enumerate(zip(loop, loop[1:] + loop[:1])):
            if name == "throat" or i % 2 == 0:                # the jambs are the outer uprights
                _wire(sea, f"{name}{side + 1}_{i}", a, b, .006)
    for i, (a, b) in enumerate(zip(outer, inner)):
        _wire(sea, f"slope{side + 1}_{i}", a, b, .005)
    for i, (y, z) in enumerate(((-DOOR_HALF, .008), (DOOR_HALF, .008))):
        _wire(sea, f"jamb{side + 1}_{i}", (side * TRAP, y, z), (side * TRAP, y, DOOR_TOP), .006)


def crab_trap(ident):
    sea = S.Sea(ident, .60)
    sea.centred = True
    _trap_frame(sea)
    _trap_mesh(sea)
    for side in (-1, 1):
        _trap_door(sea, side)
    block(sea, "bait", (-.035, -.035, .008), (.035, .035, .075), BAIT)
    for i, (x, y) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        bar(sea, f"cage{i}", ((x * .05, y * .05, .008), (x * .05, y * .05, .095), (-y * .05, x * .05, .095)), .004, WIRE)
        _wire(sea, f"foot{i}", (x * .052, y * .052, .0095), (-y * .052, x * .052, .0095), .0035)       # crosses the floor wires
    return sea
