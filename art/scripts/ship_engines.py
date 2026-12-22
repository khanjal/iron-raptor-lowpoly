"""The ships' engines, shared between craft. Each is drawn from named parts that can be told apart:

  bell           a hollow nozzle: outer skirt, rim, inner wall, glowing throat, injector spike
  ducted_fan     duct-ringed rotor: motor pod, spinner hub, blades, stator vanes
  thruster       a drum thruster: drum, nozzle ring (bell), fuel lines, pump
  rocket         a small rocket motor: propellant tank, combustion chamber, bell, feed pipe, igniter
  antigrav       an antigravity ring: ring track, wound coils, emitters pointing down
  reactor        a reactor core: glowing core in a cage of control rods, coolant pipes, end caps
  broken_drive   a torn-open drive: split housing, bent turbine blades, torn pipes
  rail           the guard rail an engine inside a craft stands behind
"""

from math import cos, radians, sin, tau

from mathutils import Vector

from ship_kit import AMBER, BLACK, CYAN, DARK, GREY, METAL, RED, chain, polar

AXES = {"y": (Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, 1, 0))), "-y": (Vector((-1, 0, 0)), Vector((0, 0, 1)), Vector((0, -1, 0))),
        "z": (Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))), "-z": (Vector((1, 0, 0)), Vector((0, -1, 0)), Vector((0, 0, -1))),
        "x": (Vector((0, -1, 0)), Vector((0, 0, 1)), Vector((1, 0, 0))), "-x": (Vector((0, 1, 0)), Vector((0, 0, 1)), Vector((-1, 0, 0)))}


def loop(centre, radius, along, axis, n):
    """A circle of n points round `axis`, `along` metres down it from `centre`."""
    u, v, w = AXES[axis]
    c = Vector(centre) + w * along
    return [c + u * (radius * cos(tau * k / n)) + v * (radius * sin(tau * k / n)) for k in range(n)]


def band(p, colour, a, b, inward=False):
    """The faces between two loops, facing out from their middle (or in)."""
    middle = sum(a + b, Vector()) / (len(a) + len(b))
    for i in range(len(a)):
        j = (i + 1) % len(a)
        face = [a[i], a[j], b[j], b[i]]
        if inward:
            p.poly(colour, face, toward=middle)
        else:
            p.poly(colour, face, away_from=middle)


def disc(p, colour, ring, axis):
    p.poly(colour, ring, facing=tuple(AXES[axis][2]))


def bell(p, centre, radius, length, axis="y", n=8, skin=METAL, glow=AMBER):
    """A nozzle whose mouth opens along `axis`, starting at `centre` (the throat end)."""
    outer_back, outer_mouth = loop(centre, radius * 0.6, 0.0, axis, n), loop(centre, radius, length, axis, n)
    inner_mouth, inner_back = loop(centre, radius * 0.84, length, axis, n), loop(centre, radius * 0.42, length * 0.2, axis, n)
    band(p, skin, outer_back, outer_mouth)
    p.poly(skin, outer_back, facing=tuple(-AXES[axis][2]))             # the throat end is shut from behind
    for i in range(n):
        j = (i + 1) % n
        p.poly(GREY, [outer_mouth[i], outer_mouth[j], inner_mouth[j], inner_mouth[i]], facing=tuple(AXES[axis][2]))
    band(p, DARK, inner_mouth, inner_back, inward=True)
    disc(p, glow, inner_back, axis)
    disc(p, skin, outer_back, axis)
    spike = Vector(centre) + AXES[axis][2] * (length * 0.62)
    low = loop(centre, radius * 0.18, length * 0.2 - 0.008, axis, 5)
    for i in range(5):
        p.poly(METAL, [low[i], low[(i + 1) % 5], spike], away_from=Vector(centre) + AXES[axis][2] * (length * 0.25))


def ducted_fan(p, centre, radius, blades=6, blade=GREY):
    """Rotor, hub, stators and motor pod for a duct of inner radius `radius` with a vertical axis (the duct is the craft's)."""
    x, y, z = centre
    p.cyl(DARK, (x, y, z - 0.2), radius * 0.27, 0.34, n=8)                                  # motor pod
    p.cyl(METAL, (x, y, z + 0.02), radius * 0.2, 0.12, n=8)                                 # hub
    p.cyl(AMBER, (x, y, z + 0.14), radius * 0.2, 0.14, n=8, top_radius=radius * 0.04)       # spinner
    for k in range(blades):
        dx, dy = polar(radius * 0.56, k * 360 / blades)
        p.box(blade, (x + dx, y + dy, z), (radius * 0.76, radius * 0.24, 0.035), rot=(22, 0, k * 360 / blades))
    for k in range(3):
        dx, dy = polar(radius * 0.62, k * 120 + 25)
        p.box(METAL, (x + dx, y + dy, z - 0.2), (radius * 0.82, 0.07, 0.1), rot=(0, 0, k * 120 + 25))


def thruster(p, centre, radius, axis="y", lines=RED, glow=AMBER):
    """A drum thruster pointing along `axis` from `centre`, the front face of its drum: drum, nozzle ring, two fuel lines and a pump."""
    u, v, w = AXES[axis]
    o = Vector(centre)
    front, back = loop(centre, radius, 0.0, axis, 10), loop(centre, radius, radius * 0.9, axis, 10)
    band(p, GREY, front, back)
    p.poly(DARK, front, facing=tuple(-w))
    disc(p, DARK, back, axis)
    bell(p, tuple(o + w * (radius * 0.9)), radius * 0.86, radius * 0.95, axis, glow=glow)
    pump = o + w * (radius * 0.25) + v * (radius * 1.08)
    p.cyl(METAL, tuple(pump), radius * 0.26, radius * 0.45, n=6)
    for s in (-1, 1):
        chain(p, lines, [tuple(pump + u * (s * radius * 0.2)), tuple(o + w * (radius * 0.45) + u * (s * radius * 0.9) + v * (radius * 0.75)),
                         tuple(o + w * (radius * 1.05) + u * (s * radius * 0.72) + v * (radius * 0.4))], radius * 0.09)


def rocket(p, throat, size, axis="y"):
    """A small solid motor: tank, chamber, bell, feed pipe and igniter; `throat` is where the bell starts."""
    _, v, w = AXES[axis]
    o = Vector(throat)
    bell(p, throat, size, size * 1.3, axis)
    chamber = [loop(throat, size * 0.5, -size * 0.7, axis, 8), loop(throat, size * 0.5, 0.0, axis, 8)]
    band(p, DARK, *chamber)
    p.poly(DARK, chamber[0], facing=tuple(-w))
    tank = [loop(throat, size * f, -size * a, axis, 8) for f, a in ((0.3, 2.3), (0.82, 1.9), (0.82, 1.1), (0.3, 0.7))]
    for a, b in zip(tank, tank[1:]):
        band(p, RED, a, b)
    p.poly(RED, tank[0], facing=tuple(-w))                                                 # the far end: it looks away from the mouth
    chain(p, METAL, [tuple(o - w * size * 1.5 + v * size * 0.82), tuple(o - w * size * 0.35 + v * size * 0.95), tuple(o - w * size * 0.2 + v * size * 0.45)], size * 0.14)
    p.cyl(CYAN, tuple(o - w * size * 0.35 - v * size * 0.62), size * 0.14, size * 0.3, n=6)


def antigrav(p, centre, radius, coils, coil_size=0.3, glow=CYAN, emitters=True):
    """A ring track with wound coils round it and an emitter cone under each."""
    x, y, z = centre
    for k in range(coils):
        a, b = polar(radius, k * 360 / coils), polar(radius, (k + 1) * 360 / coils)
        chain(p, METAL, [(x + a[0], y + a[1], z), (x + b[0], y + b[1], z)], coil_size * 0.3)
    for k in range(coils):
        deg = (k + 0.5) * 360 / coils
        dx, dy = polar(radius * cos(radians(180 / coils)), deg)
        p.box(DARK, (x + dx, y + dy, z), (coil_size, coil_size * 1.25, coil_size), rot=(0, 0, deg))
        for off in (-0.33, 0.0, 0.33):
            ox, oy = -sin(radians(deg)) * off * coil_size, cos(radians(deg)) * off * coil_size
            p.box(AMBER, (x + dx + ox, y + dy + oy, z), (coil_size * 1.12, coil_size * 0.16, coil_size * 1.12), rot=(0, 0, deg))
        if emitters:
            p.cyl(glow, (x + dx, y + dy, z - coil_size * 0.8), coil_size * 0.45, coil_size * 0.6, n=6, top_radius=coil_size * 0.2)


def reactor(p, where, height, radius=0.36, glow=CYAN, pipes=True):
    """A core standing on the floor at `where`: caps, glowing column, four control rods with drive heads, two coolant pipes down to the deck."""
    x, y, z = where
    p.cyl(DARK, (x, y, z + 0.12), radius, 0.24, n=8)
    p.cyl(DARK, (x, y, z + height - 0.2), radius, 0.2, n=8)
    p.cyl(glow, (x, y, z + (height - 0.06) / 2), radius * 0.42, height - 0.5, n=8)
    for f in [f for f in (0.34, 0.54, 0.72) if height * f < height - 0.33]:      # a short core has no room for the top discs
        p.cyl(METAL, (x, y, z + height * f), radius * 0.56, 0.06, n=8)
    for k in range(4):
        dx, dy = polar(radius * 0.76, 45 + 90 * k)
        p.box(GREY, (x + dx, y + dy, z + height / 2), (0.05, 0.05, height - 0.4))
        p.cyl(RED, (x + dx, y + dy, z + height - 0.05), 0.045, 0.1, n=6)
    if pipes:
        for s in (-1, 1):
            chain(p, AMBER, [(x, y + s * radius * 0.7, z + height - 0.3), (x, y + s * radius * 1.35, z + height - 0.45), (x, y + s * radius * 1.35, z + 0.02)], 0.09)


def half_housing(p, centre, radius):
    """Half of a drum casing with a wall of some thickness, every edge of it closed."""
    mid = Vector(centre)
    back = loop(centre, radius, -radius * 0.7, "y", 10)[:6]
    front = loop(centre, radius, radius * 0.5, "y", 10)[:6]
    rows = [[back[k], front[k]] for k in range(6)]
    inner = [[q + (Vector((mid.x, q.y, mid.z)) - q) * 0.08 for q in row] for row in rows]
    for k in range(5):
        p.poly(GREY, [rows[k][0], rows[k + 1][0], rows[k + 1][1], rows[k][1]], away_from=mid)
        p.poly(DARK, [inner[k][0], inner[k + 1][0], inner[k + 1][1], inner[k][1]], toward=mid)
        for end, way in ((0, -1), (1, 1)):
            p.poly(GREY, [rows[k][end], rows[k + 1][end], inner[k + 1][end], inner[k][end]], facing=(0, way, 0))
    for k in (0, 5):
        p.poly(GREY, [rows[k][0], rows[k][1], inner[k][1], inner[k][0]], facing=(0, 0, -1))


def broken_drive(p, centre, radius, yaw):
    """A drive thrown open: half its housing, a turbine wheel with bent blades and torn pipes, lying at `centre`."""
    x, y, z = centre
    half_housing(p, (x, y, z), radius)
    p.cyl(METAL, (x, y, z), radius * 0.28, radius * 0.5, n=8, axis="y")
    p.cyl(BLACK, (x, y - radius * 0.3, z), radius * 0.16, 0.1, n=8, axis="y")
    for k in range(9):
        deg = k * 40 + yaw
        dx, dz = polar(radius * 0.59, deg)                  # from the hub to just short of the casing wall
        p.box(METAL if k % 4 else AMBER, (x + dx, y - radius * 0.12 * (k % 3), z + dz), (radius * 0.63, 0.06, radius * 0.18), rot=(20, -deg, 0))
    for k, (dx, dz) in enumerate(((-1.25, 0.2), (1.2, -0.1), (0.3, 1.35))):
        chain(p, RED if k else AMBER, [(x, y + radius * 0.3, z), (x + dx * radius * 0.7, y + radius * 0.6, z + dz * radius * 0.8),
                                       (x + dx * radius, y + radius * (0.2 + 0.3 * k), max(0.05, z + dz * radius * 0.5))], radius * 0.14)


def rail(p, points, floor, height=0.95, colour=GREY):
    top = [(x, y, floor + height) for x, y in points]
    chain(p, colour, top, 0.06)
    for x, y in points:
        chain(p, colour, [(x, y, floor), (x, y, floor + height)], 0.06)
