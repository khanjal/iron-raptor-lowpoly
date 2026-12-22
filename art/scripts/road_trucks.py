"""Highway trucks (docs/assets/briefs/roadside.md, group G): the long-nose conventional sleeper tractor and the parts later trucks share.

Faces -Y, wheels on the road, 1 unit = 1 m, the driver at +X. Built by road_build.py.

Shared parts (functions with parameters, for the flat-nose, the 1950s day cab, the wrecker and the fuel truck): frame_rails, tire,
wheel_face, steer_wheel, dual_wheels, steer_axle, drive_axle, fuel_tank, stack, air_tank, mud_flap, fifth_wheel, inline_six, radiator.

RS_SemiTruck_01, parts (size in m, where, what carries them):
  part            size (w x d x h)      where (y from - to, z)        attaches to
  bumper          2.50 x 0.22 x 0.45    -3.95..-3.73, 0.35..0.80      irons on the rail ends
  frame rails     0.07 x 8.47 x 0.28    -3.53..4.935, 0.74..1.02      cross members, the axles' springs
  Hood (part)     2.48 x 2.05 x 1.20    -3.66..-1.62, 0.76..2.06      hinge pin on two irons at y -3.60, z 0.84
  grille          1.08 x 0.08 x 0.90    -3.66, 0.86..1.76             hood nose
  radiator, fan   0.84 x 0.20 x 0.92    -3.48..-3.28, 0.78..1.70      ears on the rails, shaft to the engine
  engine          0.75 x 1.35 x 1.05    -3.16..-1.80, 0.62..1.67      two mounts a side on the rails
  gearbox         0.40 x 0.95 x 0.40    -1.80..-0.85, 0.68..1.08      flywheel housing
  wheels          r 0.52                steer y -2.80, drive 3.22/4.40  spindles and axle tubes
  cab             2.34 x 1.57 x 1.65    -1.62..-0.05, 1.10..2.75      floor on the rails' body mounts
  sleeper         2.34 x 1.85 x 2.62    -0.05..1.80, 1.10..3.72       cab's rear posts and floor
  fairing         2.24 x 2.50 x 1.15    -0.70..1.80, 2.75..3.90       cab and sleeper roofs
  fuel tanks      r 0.30 x 2.20         -1.45..0.75, 0.38..0.98       straps and irons on the rails
  side boxes      0.71 x 1.05 x 0.53    0.90..1.95, 0.45..0.98        irons on the rails
  hatch boxes     1.11 x 0.735 x 0.45   0.99..1.73, 1.25..1.70        sleeper floor, bunk, wall panels; partition at x 0
  stacks          r 0.075 x 2.50        y 1.95, x +-1.00, 1.05..3.55  elbows of the cross pipe, clamps on the sleeper
  fifth wheel     0.96 x 1.08 x 0.17    3.28..4.36, top 1.19          angle plate on the rails
  mud flaps       0.58 x 0.02 x 0.75    4.935..4.95, 0.22..0.975      arm on the rail ends
Behind the sleeper nothing above 1.15 is nearer than 1.65 to the pin (FifthWheel, y 3.70), so a coupled trailer turns 90.
"""

import math
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))

import bpy  # noqa: E402,F401  (bpy before mathutils)
import bmesh  # noqa: E402
from mathutils import Vector as V  # noqa: E402

import appliance_kit as kit  # noqa: E402
import engines  # noqa: E402
import fresh_lib as lib  # noqa: E402
import fresh_vehicles as fv  # noqa: E402
import props_lib  # noqa: E402

BODY, STRIPE = "cloth_red", "paint_white"               # body and stripe
CHROME, TANK, STACK = "metal_galv", "office_grey", "siding_grey"            # front bright-work, fuel tanks, stacks and cleaners
RIM, HARDWARE, FITTING = "beard_grey", "hair_grey", "concrete"              # for wheels, for mirrors with handles, for horns
STORE, DARK, SPRING = "grey_cat", "metal_dark", "black_c"                   # for boxes and deck plate, the frame, and springs with air tanks
BLK, VOIDS, TIRE, RUBBER = "black", "shadow", "rubber", "rubber_b"         # for seals, slots and holes, tires, and hoses with flaps
GLASS, MIRROR_GLASS = "clear_glass", "glass"
CABIN, CUSHION, LINER = "office_dark", "fabric_grey", "enamel_cream"
PANEL, GRIP = "screen", "black_b"                                           # instrument panels, the steering wheel
CURTAIN, TIE = "fabric_mustard", "leather_brown"
AMBER, LAMP, TAIL, NEEDLE = "orange_cat", "paint_yellow", "label_red", "flannel"
PLATE, DIAL, CANISTER = "label_white", "paper", "egg_white"
ENGINE, HEAD, COVERS, MANIFOLD = "grey_suit", "fur_grey", "gold", "rust"
DRIVE, FAN = "wood_grey", "book_blue"                                     # turbo and alternator, the fan
AIR_LINES = ("cap_red", "label_blue", "shoe_black")                         # emergency air, service air, electric
HORN = "rock"
FRAME_WOOD, DOOR_WOOD, MATTRESS, BLANKET, PILLOW = "wood_light", "wood_dark", "linen", "fabric_blue", "porcelain"

HINGE = "hinge"
SPIN = "spin"
CARGO, SLOTS = "cargo", "slots"       # the kinds of marker
SIDES = ((1, "L"), (-1, "R"))       # the sign of x and its letter: the driver's side is +X
STRIPE_Z = (1.48, 1.62)
EPS = 0.0003                        # m two neighboring solids overlap, so that they share no edge

# ----- the tractor's stations ----------------------------------------------------------------------------------------------------
STEER_Y, DRIVE_Y, WHEEL_R = -2.80, (3.22, 4.40), 0.52
FRAME_END = 4.935                     # the rear end of the rails
ROUND = 16                          # the corners of a tire, its flange and its hub
RAIL_IN, RAIL_OUT, RAIL_Z0, RAIL_Z1 = 0.40, 0.47, 0.74, 1.02
FLOOR = 1.25
CAB_X, WALL_IN = 1.17, 1.11
SHOULDER, BELT = 1.92, 2.06
CAB_Y0, CAB_Y1, SLEEPER_Y1 = -1.62, -0.05, 1.80
DOOR_Y0, DOOR_Y1 = -1.49, -0.43
ROOF_IN, ROOF_OUT, SLEEPER_IN, SLEEPER_OUT = 2.66, 2.75, 3.66, 3.72
HIP = (0.55, -0.70, FLOOR + fv.SEAT_DROP)
FIFTH_Y, FIFTH_TOP = 3.70, 1.19
HOOD_PIVOT = (0.0, -3.60, 0.84)
HOOD_Y0, HOOD_Y1 = -3.60, -1.624
HOOD_W = ((HOOD_Y0, 0.62), (-2.45, 0.76), (HOOD_Y1, 0.76))       # the hood's half width along the truck
HOOD_TOP = ((HOOD_Y0, 1.78), (HOOD_Y1, 2.06))                    # its crown
HATCH_Y, HATCH_Z = (1.00, 1.68), (1.24, 1.71)
BOX_Y, BOX_WALL = (0.991, 1.726), 0.006   # the boxes behind the hatches: from the bunk's front board to under its back edge
BOX_FLOOR, BOX_TOP = 1.253, 1.695


# ===== small solids ===============================================================================================================
def box(p, color, x0, x1, y0, y1, z0, z1):
    fv.span(p, color, x0, x1, y0, y1, z0, z1)


def side_prism(p, color, yz, x0, x1):
    """A polygon drawn in the side view, extruded from x0 to x1."""
    fv.prism(p, color, yz, x0, x1)


def front_prism(p, color, xz, y0, y1):
    """A polygon drawn in the front view, extruded from y0 to y1."""
    fv.hexa(p, color, [(x, y0, z) for x, z in xz], [(x, y1, z) for x, z in xz])


def plan_prism(p, color, xy, z0, z1):
    """A polygon drawn from above, extruded from z0 to z1."""
    fv.hexa(p, color, [(x, y, z0) for x, y in xy], [(x, y, z1) for x, y in xy])


def pipe(p, color, points, radius, n=None):
    """A round pipe or bar along a path: three-sided when thin."""
    lib.sweep(p, color, points, radius, n=n or (3 if radius < 0.03 else 4))


def turned(p, color, axis, profile, center, n=8, phase=0.0):
    """A solid of revolution along `axis`: (position, radius) pairs round center, the two other coordinates."""
    lib.lathe(p, color, profile, centre=center, axis=axis, n=n, phase=phase)


def dot(p, color, axis, at, deep, center, radius, n=6):
    """A short round disc: its face at `at` along `axis`, running `deep` back (signed) into what carries it."""
    a, b = sorted((at, at - deep))
    turned(p, color, axis, [(a, radius), (b, radius)], center, n=n)


def lamp(p, color, axis, at, deep, center, radius, n=6):
    """A domed lens: its point at `at` along `axis`, its round base `deep` back (signed) in what carries it."""
    k = "xyz".index(axis)

    def point(along, u, v):
        q = [center[0] + u, center[1] + v]
        q.insert(k, along)
        return V(q)

    bm = bmesh.new()
    base = [bm.verts.new(point(at - deep, radius * math.cos(math.tau * i / n), radius * math.sin(math.tau * i / n))) for i in range(n)]
    tip = bm.verts.new(point(at, 0.0, 0.0))
    faces = [(bm.faces.new((base[i], base[(i + 1) % n], tip)), color) for i in range(n)]
    faces.append((bm.faces.new(base), color))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    kit._pour(p, faces)
    bm.free()


def slab_face(p, color, outline, place, facing, back, marks=()):
    """A closed flat plate with its markings in it; `back` is the vector from its face to its back."""
    kit.painted(p, color, outline, list(marks), place, facing, depth=V(back))


def rings_between(p, rings, colors):
    """One closed surface through four-cornered rings, a color to each band."""
    kit.skin(p, [[V(q) for q in ring] for ring in rings], list(colors) + [colors[0], colors[-1]])


def faceted(p, rings, pick):
    """One closed surface through the rings, the face k of band i in color pick(i, k): holes and slots are color in the surface.
    A pair of colors splits that face into two triangles. The end caps take the color of the first and last bands."""
    bm = bmesh.new()
    rows = [[bm.verts.new(V(q)) for q in ring] for ring in rings]
    n = len(rows[0])
    faces = []
    for i, (a, b) in enumerate(zip(rows, rows[1:])):
        for k in range(n):
            quad, shade = (a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]), pick(i, k)
            if isinstance(shade, tuple):
                faces.append((bm.faces.new(quad[:3]), shade[0]))
                faces.append((bm.faces.new((quad[0], quad[2], quad[3])), shade[1]))
            else:
                faces.append((bm.faces.new(quad), shade))
    faces.append((bm.faces.new(rows[0]), pick(0, 1)))
    faces.append((bm.faces.new(rows[-1][::-1]), pick(len(rows) - 2, 1)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    kit._pour(p, faces)
    bm.free()


def panel(p, s, y0, y1, z0, z1, lean=0.0, x_out=CAB_X, x_in=WALL_IN, inside=None):
    """An upright side panel on side s with the stripe band cut into it; above SHOULDER its outer face leans in by `lean`. `inside` is
    the color of its inner face where that is lined."""
    levels = sorted({z0, z1} | {z for z in STRIPE_Z + ((SHOULDER,) if lean else ()) if z0 < z < z1})
    rings = []
    for z in levels:
        out = x_out - (lean * (z - SHOULDER) / (BELT - SHOULDER) if lean and z > SHOULDER else 0.0)
        rings.append([(s * out, y0, z), (s * out, y1, z), (s * x_in, y1, z), (s * x_in, y0, z)])
    colors = [STRIPE if STRIPE_Z[0] <= (low + high) / 2 <= STRIPE_Z[1] else BODY for low, high in zip(levels, levels[1:])]
    faceted(p, rings, lambda i, k: inside if inside and k == 2 else colors[i])


def wall(p, s, y0, y1, z0, z1):
    """A stretch of the sleeper's side wall: body paint outside, lining inside."""
    rings = [[(s * CAB_X, y0, z), (s * CAB_X, y1, z), (s * WALL_IN, y1, z), (s * WALL_IN, y0, z)] for z in (z0, z1)]
    faceted(p, rings, lambda i, k: LINER if k == 2 else BODY)


def pin(p, at, axis, lo, hi, half=0.006):
    """A three-sided hinge pin of the body along `axis` from lo to hi through the point `at`: a part turns about it."""
    k = "xyz".index(axis)
    u, v = [i for i in range(3) if i != k]
    ends = []
    for along in (lo, hi):
        ring = []
        for du, dv in ((-half, -half), (half, -half), (0.0, half)):
            q = list(at)
            q[k], q[u], q[v] = along, at[u] + du, at[v] + dv
            ring.append(q)
        ends.append(ring)
    faceted(p, ends, lambda i, face: DARK)


def hinge(p, axis, center, radius, length, collars, color, toward):
    """A moving part's rounded hinge edge with two knuckles. `toward` points from the pin at the body: a corner of each knuckle
    looks that way, 0.3 mm short of the body's face (GAP from the edge), so the knuckles carry the part and never cut the face."""
    k = "xyz".index(axis)
    pin = V((0.0, 0.0, 0.0))
    pin[k] = 1.0
    near = V(toward).normalized()
    side = pin.cross(near)

    def barrel(shade, at, r, half, n):
        rings = [[V(center) + pin * (at + end) + (near * math.cos(math.tau * i / n) + side * math.sin(math.tau * i / n)) * r
                  for i in range(n)] for end in (-half, half)]
        kit.skin(p, rings, shade)

    barrel(color, 0.0, radius, length / 2, 6)
    for off in collars:
        barrel(HARDWARE, off, radius + fv.GAP - fv.HUG, 0.035, 6)


# ===== shared truck parts =========================================================================================================
def frame_rails(p, y0, y1, crosses, z=(RAIL_Z0, RAIL_Z1), x=(RAIL_IN, RAIL_OUT)):
    """Two C rails and their cross members: crosses is (y, z0, z1) of each."""
    for s in (-1, 1):
        box(p, DARK, s * x[0], s * x[1], y0, y1, z[0], z[1])
    for y, low, high in crosses:
        box(p, DARK, -x[0] - 0.001, x[0] + 0.001, y - 0.05, y + 0.05, low, high)


def tire(p, x0, x1, y, r, plain=False):
    """A truck tire from x0 to x1, its shoulders chamfered unless it is the hidden inner one (plain); a corner rests on the road."""
    profile = [(x0, r), (x1, r)] if plain else [(x0, r - 0.07), (x0 + 0.045, r), (x1 - 0.045, r), (x1, r - 0.07)]
    turned(p, TIRE, "x", sorted(profile), (y, r), n=ROUND, phase=-math.pi / 2)


def _bridge(bm, a, b):
    """The triangles between two concentric rings of unequal counts, both starting at the same angle."""
    if not a or not b:
        raise ValueError("a ring to bridge is empty")
    ring_a, ring_b = [*a, a[0]], [*b, b[0]]
    n, m, i, j = len(a), len(b), 0, 0
    faces = []
    while i < n or j < m:
        if j >= m or (i < n and (i + 1) * m <= (j + 1) * n):
            faces.append(bm.faces.new((ring_a[i], ring_a[i + 1], ring_b[j])))
            i += 1
        else:
            faces.append(bm.faces.new((ring_a[i], ring_b[j + 1], ring_b[j])))
            j += 1
    return faces


def rim(p, x_out, out, y, z, flange, proud):
    """A wheel's disc on the tire's outer face: ten hand holes, color in the surface, between the flange and the hub. The rings of
    the holes have twenty corners, the flange and the hub sixteen."""
    face = x_out + out * 0.024
    bm = bmesh.new()

    def ring(x, radius, n):
        return [bm.verts.new(V((x, y + radius * math.cos(math.tau * k / n), z + radius * math.sin(math.tau * k / n))))
                for k in range(n)]

    back, outer = ring(x_out - out * 0.006, flange, ROUND), ring(face, 0.25, 20)
    inner, cap = ring(face, 0.165, 20), ring(x_out + out * proud, 0.05, ROUND)
    faces = [(bm.faces.new(back), RIM), (bm.faces.new(cap[::-1]), RIM)]
    faces += [(tri, RIM) for tri in _bridge(bm, back, outer) + _bridge(bm, cap, inner)]
    for j in range(20):
        quad = (outer[j], outer[(j + 1) % 20], inner[(j + 1) % 20], inner[j])
        faces.append((bm.faces.new(quad), RIM if j % 2 else VOIDS))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    kit._pour(p, faces)
    bm.free()


def wheel_face(p, x_in, x_out, out, y, z, r, flange, proud):
    """A tire from x_in to x_out with its disc and hub on the outer side."""
    tire(p, *sorted((x_in, x_out)), y, r)
    rim(p, x_out, out, y, z, flange, proud)


def steer_wheel(p, role, s, y, r=WHEEL_R, x_in=0.87, width=0.30):
    """A front wheel: one tire and a chrome disc with a pointed hub."""
    with p.part(role, pivot=(s * (x_in + width / 2), y, r), kind=SPIN, axis="x", limit=360.0):
        wheel_face(p, s * x_in, s * (x_in + width), s, y, r, r, 0.33, 0.11)


def dual_wheels(p, role, s, y, r=WHEEL_R, x_in=0.62, width=0.28, gap=0.03):
    """A dual pair on one hub: the inner tire, the drum between them and the outer wheel with the axle's flange."""
    x_mid, x_out = x_in + width + gap, x_in + 2 * width + gap
    with p.part(role, pivot=(s * (x_in + x_out) / 2, y, r), kind=SPIN, axis="x", limit=360.0):
        tire(p, *sorted((s * x_in, s * (x_in + width))), y, r, plain=True)
        turned(p, DARK, "x", sorted([(s * (x_in + width - 0.02), 0.22), (s * (x_mid + 0.02), 0.22)]), (y, r), n=6)
        wheel_face(p, s * x_mid, s * x_out, s, y, r, r, 0.31, 0.065)


def steer_axle(p, y, x_hub=0.87, rail_z=RAIL_Z0):
    """A dropped beam axle on two leaf springs, with its spindles."""
    reach = x_hub - 0.06
    pipe(p, DARK, [(-reach, y, 0.52), (-0.60, y, 0.43), (0.60, y, 0.43), (reach, y, 0.52)], 0.06)
    for s in (-1, 1):
        box(p, DARK, s * (x_hub - 0.11), s * x_hub, y - 0.07, y + 0.07, 0.45, 0.59)
        side_prism(p, SPRING, [(y - 0.50, 0.57), (y + 0.50, 0.57), (y + 0.34, 0.47), (y - 0.34, 0.47)], s * 0.40, s * 0.50)
        box(p, DARK, s * 0.41, s * 0.49, y - 0.50, y - 0.44, 0.56, rail_z + 0.002)


def drive_axle(p, y, x_hub=0.62, r=WHEEL_R):
    """An axle tube out to the wheels with its differential."""
    turned(p, DARK, "x", [(-x_hub + EPS, 0.08), (x_hub - EPS, 0.08)], (y, r), n=6)
    turned(p, DARK, "x", [(-0.17, 0.09), (-0.10, 0.165), (0.10, 0.165), (0.17, 0.09)], (y, r), n=6)


def fuel_tank(p, s, y0, y1, x=0.90, z=0.68, radius=0.30, rail=RAIL_OUT, steps=True):
    """A round chrome tank along the frame with domed ends, two straps, a filler cap, irons to the rail and two step treads."""
    ends = [(y0, radius - 0.06), (y0 + 0.06, radius), (y1 - 0.06, radius), (y1, radius - 0.06)]
    turned(p, TANK, "y", ends, (s * x, z), n=10)
    for y in (y0 + 0.28, y1 - 0.28):
        turned(p, TANK, "y", [(y - 0.035, radius + 0.008), (y + 0.035, radius + 0.008)], (s * x, z), n=10)
        box(p, DARK, s * (rail - 0.002), s * (x - radius + 0.06), y - 0.03, y + 0.03, z + 0.06, z + 0.12)
    box(p, TANK, s * (x + 0.02), s * (x + 0.11), y1 - 0.24, y1 - 0.15, z + radius - 0.02, z + radius + 0.04)
    if not steps:
        return
    for top in (z - 0.17, z + 0.20):
        box(p, TANK, s * (x + 0.20), s * (x + 0.345), y0 + 0.10, y0 + 1.02, top - 0.035, top)


def stack(p, x, y, z0, top, radius=0.075, guard=(1.85, 3.05)):
    """An upright chrome exhaust stack with a perforated heat guard and a tip cut at a slant, open and black inside."""
    n = 8
    round_ = [(math.cos(math.tau * k / n), math.sin(math.tau * k / n)) for k in range(n)]
    rings = [[V((x + radius * u, y + radius * v, z0)) for u, v in round_]]
    rings.extend([[V((x + radius * u, y + radius * v, top + 0.09 * v)) for u, v in round_],
                  [V((x + 0.80 * radius * u, y + 0.80 * radius * v, top + 0.09 * v * 0.80)) for u, v in round_],
                  [V((x + 0.80 * radius * u, y + 0.80 * radius * v, top - 0.22)) for u, v in round_]])
    kit.skin(p, rings, [STACK, STACK, VOIDS, STACK, VOIDS])
    _heat_guard(p, x, y, guard, radius + 0.03)


def _heat_guard(p, x, y, span, radius):
    """A sleeve with two rows of long slots painted in its surface."""
    z0, z1 = span
    levels = [z0 + (z1 - z0) * f for f in (0.0, 0.06, 0.45, 0.55, 0.94, 1.0)]
    angles = [math.tau * (k // 2) / 5 + (0.26 if k % 2 else -0.26) for k in range(10)]
    rings = [[V((x + radius * math.cos(a), y + radius * math.sin(a), z)) for a in angles] for z in levels]
    faceted(p, rings, lambda i, k: VOIDS if i in (1, 3) and k % 2 == 0 else STACK)


def air_tank(p, x, y0, y1, z, radius=0.11):
    """A dark air receiver along the frame."""
    turned(p, SPRING, "y", [(y0, radius), (y1, radius)], (x, z), n=6)


def mud_flap(p, s, y, x0=0.64, x1=1.22, z0=0.22, z1=0.975, rail=RAIL_OUT):
    """A rubber flap hung from an arm on the end of the frame rail."""
    box(p, DARK, s * (rail - 0.01), s * (x1 + 0.01), y - 0.035, y - 0.005, z1 - 0.01, z1 + 0.03)
    box(p, RUBBER, s * x0, s * x1, y - 0.015, y, z0, z1 + 0.012)


def fifth_wheel(p, y, top=FIFTH_TOP, half=0.48, rail_top=RAIL_Z1):
    """The coupling plate with its throat open to the rear, the jaws at the kingpin, the ramped tail and its two trunnions."""
    y0, y1 = y - 0.42, y + 0.48
    outline = [(-half, y0), (half, y0), (half, y1), (0.19, y1), (0.075, y - 0.075), (-0.075, y - 0.075), (-0.19, y1), (-half, y1)]
    plan_prism(p, DARK, outline, top - 0.055, top)
    for s in (-1, 1):
        side_prism(p, DARK, [(y1 - 0.01, top - 0.055), (y1 - 0.01, top), (y1 + 0.18, top - 0.115), (y1 + 0.18, top - 0.14)],
                   s * 0.20, s * (half - 0.001))
        box(p, SPRING, s * 0.30, s * 0.43, y - 0.17, y + 0.17, rail_top + 0.02, top - 0.05)
    for s in (-1, 1):
        plan_prism(p, DARK, [(s * 0.035, y - 0.03), (s * 0.085, y - 0.03), (s * 0.072, y + 0.09)], top - 0.05, top - 0.012)
    box(p, SPRING, -0.468, 0.468, y - 0.36, y + 0.42, rail_top - 0.002, rail_top + 0.035)
    box(p, DARK, half - 0.02, half + 0.16, y - 0.09, y - 0.06, top - 0.045, top - 0.02)


def radiator(p, y, z0, z1, half=0.40, fan_z=1.22, fan_r=0.31, ear_z=0.86):
    """A radiator core with its tanks, shroud and four-bladed fan behind it, standing on ears on the rails."""
    box(p, VOIDS, -half, half, y - 0.035, y + 0.035, z0 + 0.06, z1 - 0.06)
    for low, high in ((z0, z0 + 0.07), (z1 - 0.07, z1)):
        box(p, CHROME, -half - 0.02, half + 0.02, y - 0.05, y + 0.05, low, high)
    for s in (-1, 1):
        box(p, DARK, s * (half - 0.005), s * (RAIL_IN + 0.015), y - 0.04, y + 0.04, ear_z, ear_z + 0.06)
    ring = [(y + 0.034, fan_r + 0.02), (y + 0.11, fan_r + 0.02), (y + 0.11, fan_r + 0.045), (y + 0.034, fan_r + 0.045)]
    lib.lathe(p, VOIDS, ring, centre=(0.0, fan_z), axis="y", n=8, wrap=True)
    turned(p, DARK, "y", [(y + 0.03, 0.065), (y + 0.13, 0.055)], (0.0, fan_z), n=6)
    for k in range(4):
        a = math.tau * k / 4 + 0.6
        u, w = V((math.cos(a), 0.0, math.sin(a))), V((-math.sin(a), 0.0, math.cos(a)))
        hub = V((0.0, y + 0.085, fan_z))
        blade = [hub + u * 0.05 - w * 0.03, hub + u * fan_r - w * 0.07, hub + u * fan_r + w * 0.05, hub + u * 0.05 + w * 0.03]
        fv.hexa(p, FAN, [q + V((0, -0.008, 0)) for q in blade], [q + V((0, 0.008, 0)) for q in blade])


# ----- the diesel -----------------------------------------------------------------------------------------------------------------
def inline_six(p, at, scale=(1.0, 1.0, 1.0)):
    """A big inline six diesel, 0.75 x 1.35 x 1.05 before scaling, in engines.py's frame: sump bottom at `at`, belts towards -Y.

    Six rocker covers, intake manifold, exhaust manifold and turbo, charge pipe, fuel filters, gear cover, belt drive and flywheel
    housing. Returns where the exhaust pipe starts."""
    m = engines.Mount(p, at, scale=scale)
    m.box(ENGINE, (0, -0.05, 0.09), (0.30, 0.82, 0.18))
    m.box(ENGINE, (0, -0.04, 0.36), (0.42, 1.08, 0.40))
    m.box(HEAD, (0, -0.04, 0.635), (0.38, 1.06, 0.17))
    for k in range(6):
        m.box(COVERS, (0, -0.47 + 0.172 * k, 0.775), (0.26, 0.14, 0.13))
    turned(p, ENGINE, "y", [(m.pt((0.0, 0.49, 0.0))[1], 0.18), (m.pt((0.0, 0.66, 0.0))[1], 0.16)], (at[0], m.pt((0.0, 0.0, 0.36))[2]), n=8)
    _six_breathing(m, p)
    _six_front(m, p)
    for y in (-0.42, 0.34):
        m.box(SPRING, (0, y, 0.30), (0.82, 0.10, 0.07))
    return m.pt((0.33, 0.14, 0.62))


def _six_breathing(m, p):
    """Intake on the left of the engine's frame, exhaust and turbo on the right."""
    pipe(p, FITTING, [m.pt((-0.29, -0.46, 0.66)), m.pt((-0.29, 0.42, 0.66))], 0.085)
    pipe(p, MANIFOLD, [m.pt((0.28, -0.38, 0.53)), m.pt((0.28, 0.38, 0.53))], 0.065)
    for y in (-0.30, 0.28):
        m.rod(FITTING, (-0.17, y, 0.62), (-0.29, y, 0.66), 0.08)
        m.rod(MANIFOLD, (0.17, y, 0.60), (0.28, y, 0.53), 0.075)
    base = m.pt((0.31, 0.12, 0.66))
    turned(p, DRIVE, "y", [(base[1] - 0.10, 0.11), (base[1] + 0.07, 0.11)], (base[0], base[2]), n=8)
    pipe(p, FITTING, [m.pt((0.31, 0.12, 0.72)), m.pt((0.26, 0.02, 0.95)), m.pt((-0.20, -0.10, 0.94)), m.pt((-0.29, -0.14, 0.70))],
         0.065)
    low = m.pt((-0.27, -0.05, 0.25))
    turned(p, CANISTER, "z", [(low[2], 0.065), (low[2] + 0.24, 0.065)], (low[0], low[1]), n=6)
    m.box(HEAD, (-0.25, 0.25, 0.40), (0.10, 0.24, 0.13))


def _six_front(m, p):
    """Gear cover, the pulleys with their belts and the alternator."""
    m.box(HEAD, (0, -0.60, 0.40), (0.40, 0.08, 0.48))
    for x, z, r in ((0.0, 0.22, 0.13), (0.02, 0.63, 0.085), (-0.22, 0.60, 0.065)):
        px, y, pz = m.pt((x, -0.655, z))
        turned(p, DRIVE, "y", [(y - 0.02, r), (y + 0.03, r)], (px, pz), n=6)
    m.rod(RUBBER, (-0.11, -0.657, 0.25), (-0.06, -0.657, 0.65), 0.024)
    m.box(DRIVE, (-0.21, -0.585, 0.56), (0.13, 0.11, 0.13))


# ===== the hood ===================================================================================================================
def _hood_width(y):
    return fv.interp(list(HOOD_W), y)


def _hood_top(y):
    return fv.interp(list(HOOD_TOP), y)


def _hood_wall(p, s, ya, yb, z0=1.04):
    """One stretch of a hood side: the lower band, the stripe and up to the shoulder."""
    wa, wb = _hood_width(ya), _hood_width(yb)
    levels = [z0] + [z for z in STRIPE_Z if z > z0 + 0.002]
    rings = []
    for z in levels + [None]:
        za = _hood_top(ya) - 0.12 if z is None else z
        zb = _hood_top(yb) - 0.12 if z is None else z
        rings.append([(s * wa, ya, za), (s * wb, yb, zb), (s * (wb - 0.035), yb, zb), (s * (wa - 0.035), ya, za)])
    colors = [BODY, STRIPE, BODY] if len(levels) == 3 else [STRIPE, BODY]
    rings_between(p, rings, colors)


def _hood_lid(p, s, ya, yb):
    """The rounded shoulder and the crown of one side of the hood's top."""
    ends = [(y, _hood_width(y), _hood_top(y)) for y in (ya, yb)]
    shoulder = [[(s * w, y, t - 0.121), (s * (w - 0.09), y, t - 0.035), (s * (w - 0.10), y, t - 0.065), (s * (w - 0.035), y, t - 0.122)]
                for y, w, t in ends]
    crown = [[(s * (w - 0.089), y, t - 0.035), (-s * EPS, y, t), (-s * EPS, y, t - 0.035), (s * (w - 0.099), y, t - 0.064)]
             for y, w, t in ends]
    fv.hexa(p, BODY, *shoulder)
    fv.hexa(p, BODY, *crown)


def _hood_side(p, s):
    """A side of the hood with its louvered vent behind the front wheel."""
    _hood_wall(p, s, HOOD_Y0, -2.45 + EPS)
    y0, w = -2.45 - EPS, HOOD_W[1][1]
    _hood_wall(p, s, y0, HOOD_Y1, STRIPE_Z[0] - EPS)
    slots = [(VOIDS, fv.rect(-2.12 + 0.03 * k, -1.76 + 0.03 * k, 1.22 + 0.08 * k, 1.26 + 0.08 * k)) for k in range(2)]
    slab_face(p, BODY, fv.rect(y0, HOOD_Y1, 1.04, STRIPE_Z[0]), lambda u, v: (s * (w - 0.0005), u, v), (s, 0, 0), (-s * 0.035, 0, 0), slots)
    for ya, yb in ((HOOD_Y0, -2.45 + EPS), (y0, HOOD_Y1)):
        _hood_lid(p, s, ya, yb)


def _fender(p, s):
    """The rounded front fender: a crown over the steer wheel with a lip, from the nose down to behind the tire."""
    crown = ((-3.575, 0.98), (-3.47, 1.22), (-3.16, 1.37), (-2.80, 1.40), (-2.47, 1.34), (-2.20, 1.17), (-1.95, 0.86))
    arch = ((-3.43, 0.79), (-3.27, 0.94), (-3.05, 1.075), (-2.80, 1.13), (-2.55, 1.075), (-2.33, 0.94), (-2.13, 0.79))
    rings = []
    for (yt, zt), (ya, za) in zip(crown, arch):
        wt, wa = _hood_width(yt) - 0.02, _hood_width(ya) - 0.02
        lip = za + 0.6 * (zt - za)
        rings.append([V((s * wt, yt, zt)), V((s * 1.13, yt, zt - 0.005)), V((s * 1.205, yt, zt - 0.03)),
                      V((s * 1.24, (yt + ya) / 2, lip - 0.01)), V((s * 1.24, ya, za)), V((s * wa, ya, za))])
    kit.skin(p, rings, BODY)
    box(p, AMBER, s * 1.236, s * 1.252, -3.33, -3.19, 1.09, 1.14)


def _headlamps(p, s):
    """A chrome pod on the fender's nose with two round lamps and a turn lamp under them."""
    side = [(0.74, 1.10), (0.78, 1.06), (1.17, 1.06), (1.21, 1.10), (1.21, 1.31), (1.16, 1.36), (0.80, 1.36), (0.74, 1.30)]
    front_prism(p, CHROME, [(s * x, z) for x, z in side], -3.565, -3.34)
    for x in (0.87, 1.08):
        lamp(p, LAMP, "y", -3.592, -0.032, (s * x, 1.245), 0.09)
    box(p, AMBER, s * 0.82, s * 1.13, -3.575, -3.56, 1.085, 1.135)


def _grille(p):
    """The tall chrome grille: a surround with cut upper corners, a dark core and upright bars."""
    outer = [(-0.54, 0.86), (0.54, 0.86), (0.54, 1.62), (0.42, 1.765), (-0.42, 1.765), (-0.54, 1.62)]
    inner = [(-0.465, 0.935), (0.465, 0.935), (0.465, 1.59), (0.385, 1.69), (-0.385, 1.69), (-0.465, 1.59)]
    slab_face(p, CHROME, outer, lambda u, v: (u, -3.685, v), (0, -1, 0), (0, 0.09, 0), [(None, inner)])
    front_prism(p, VOIDS, [(x * 1.02, z + (-0.008 if z < 1.2 else 0.008)) for x, z in inner], -3.63, -3.60)
    for k in range(7):
        x = -0.39 + 0.13 * k
        top = min(1.695, 1.69 + (0.385 - abs(x)) * 1.2) if abs(x) > 0.385 else 1.695
        box(p, CHROME, x - 0.017, x + 0.017, -3.668, -3.625, 0.93, top)


def _hood(p):
    """The whole nose: hood, fenders, grille and headlamps, tipping forward about its front low corner."""
    with p.part("Hood", pivot=HOOD_PIVOT, kind=HINGE, axis="x", limit=65.0):
        hinge(p, "x", HOOD_PIVOT, 0.018, 0.92, (-0.38, 0.38), DARK, (0, 0, -1))
        box(p, DARK, -0.455, 0.455, -3.60, -3.575, 0.84, 0.872)
        for s in (-1, 1):
            _hood_side(p, s)
            _fender(p, s)
            _headlamps(p, s)
        w, t = HOOD_W[0][1], HOOD_TOP[0][1]
        nose = [(-w + 0.002, 0.862), (w - 0.002, 0.862), (w - 0.002, t - 0.121), (w - 0.09, t - 0.036), (0.0, t - 0.001),
                (-w + 0.09, t - 0.036), (-w + 0.002, t - 0.121)]
        front_prism(p, BODY, nose, -3.602, -3.56)
        _grille(p)
        ridge = [(y, _hood_top(y) + 0.004) for y in (HOOD_Y0 - 0.01, HOOD_Y1 - 0.02)]
        pipe(p, CHROME, [(0.0, y, z) for y, z in ridge], 0.015)
        side_prism(p, CHROME, [(-3.60, 1.775), (-3.47, 1.795), (-3.52, 1.875), (-3.575, 1.845)], -0.018, 0.018)


def _hood_irons(p):
    """The two fixed irons at the ends of the hood's barrel, each with the pin that carries it."""
    y, z = HOOD_PIVOT[1], HOOD_PIVOT[2]
    for s in (-1, 1):
        box(p, DARK, s * 0.462, s * 0.50, y - 0.012, y + 0.085, 0.76, z + 0.012)
        pin(p, (0.0, y, z), "x", s * 0.459, s * 0.463)


# ===== chassis ====================================================================================================================
def _bumper(p):
    outline = [(-1.25, -3.80), (-1.13, -3.95), (1.13, -3.95), (1.25, -3.80), (1.25, -3.74), (-1.25, -3.74)]
    plan_prism(p, CHROME, outline, 0.36, 0.80)
    for s in (-1, 1):
        lamp(p, LAMP, "y", -3.975, -0.03, (s * 0.86, 0.56), 0.08)
        box(p, VOIDS, s * 0.41, s * 0.49, -3.956, -3.945, 0.53, 0.59)
        box(p, DARK, s * 0.41, s * 0.46, -3.745, -3.50, 0.62, 0.745)
    slab_face(p, PLATE, fv.rect(-0.17, 0.17, 0.48, 0.64), lambda u, v: (u, -3.957, v), (0, -1, 0), (0, 0.012, 0),
              [(CABIN, fv.rect(-0.12, 0.12, 0.54, 0.58))])


def _engine_room(p):
    """What the hood hides: radiator, engine, gearbox, hoses, coolant tank and the air cleaners' trunks."""
    radiator(p, -3.44, 0.78, 1.66)
    with fv.tag(p, "engine"):
        outlet = inline_six(p, (0.0, -2.48, 0.62))
    pipe(p, DARK, [(0.0, -3.33, 1.22), (0.0, -3.13, 1.235)], 0.045)
    pipe(p, RUBBER, [(0.22, -3.43, 1.58), (0.18, -3.22, 1.64), (0.06, -2.98, 1.38)], 0.05)
    pipe(p, RUBBER, [(-0.26, -3.43, 0.86), (-0.28, -3.25, 0.84), (-0.16, -3.06, 0.90)], 0.05)
    turned(p, ENGINE, "y", [(-1.825, 0.20), (-0.85, 0.13)], (0.0, 0.89), n=8)
    box(p, ENGINE, -0.19, 0.19, -1.40, -1.05, 0.72, 1.06)
    box(p, CANISTER, 0.46, 0.70, -1.76, -1.619, 1.46, 1.74)
    pipe(p, RUBBER, [(-0.29, -2.66, 1.28), (-0.50, -2.20, 1.50), (-0.55, -1.61, 1.62)], 0.09, n=6)
    pipe(p, RUBBER, [(0.58, -1.74, 1.47), (0.50, -2.20, 1.20), (0.32, -3.40, 0.90)], 0.022)
    box(p, DARK, 0.27, 0.36, -3.43, -3.30, 0.86, 0.92)
    return outlet


def _air_cleaner(p, s):
    """A chrome air cleaner can on the cowl beside the hood, on its iron."""
    x, y = s * 0.975, -1.80
    profile = [(1.43, 0.10), (1.48, 0.15), (1.95, 0.15), (2.04, 0.06)]
    turned(p, STACK, "z", profile, (x, y), n=8)
    for z in (1.55, 1.845):
        box(p, DARK, x - 0.04, x + 0.04, y + 0.13, -1.618, z - 0.02, z + 0.02)


def _exhaust(p, outlet):
    """From the turbo down under the cab, up behind the sleeper and across to both stacks."""
    path = [outlet, (0.48, -2.0, 1.02), (0.53, -1.70, 0.66), (0.53, 1.66, 0.66), (0.53, 1.95, 0.90), (0.53, 1.95, 1.0)]
    pipe(p, DARK, path, 0.062)
    turned(p, STACK, "y", [(0.37, 0.085), (1.07, 0.085)], (0.53, 0.66), n=6)
    pipe(p, STACK, [(-1.0, 1.95, 1.0), (1.0, 1.95, 1.0)], 0.08)
    for s in (-1, 1):
        stack(p, s * 1.0, 1.95, 1.05, 3.52)
    box(p, STACK, -1.06, 1.06, SLEEPER_Y1 - 0.002, 1.853, 2.42, 2.48)          # the bar that holds both stacks to the sleeper


def _suspension(p):
    """The two drive axles, air springs, walking beams and the driveshaft."""
    for y in DRIVE_Y:
        drive_axle(p, y)
        box(p, SPRING, -0.535, 0.535, y - 0.09, y + 0.09, 0.65, 0.755)
    for s in (-1, 1):
        box(p, DARK, s * 0.43, s * 0.54, DRIVE_Y[0] - 0.22, DRIVE_Y[1] + 0.22, 0.58, 0.665)
    pipe(p, SPRING, [(0.0, -0.87, 0.89), (0.0, 0.55, 0.78), (0.0, DRIVE_Y[0] - 0.10, 0.56)], 0.065)
    pipe(p, SPRING, [(0.0, DRIVE_Y[0] + 0.10, 0.54), (0.0, DRIVE_Y[1] - 0.10, 0.54)], 0.058)


def _side_boxes(p):
    """The battery box on the passenger's side and the tool box on the driver's."""
    for s in (-1, 1):
        box(p, STORE, s * (RAIL_OUT - 0.002), s * 1.17, 0.90, 1.95, 0.45, 0.94)
        box(p, STORE, s * (RAIL_OUT - 0.003), s * 1.18, 0.89, 1.96, 0.935, 0.985)


def _air_system(p):
    """Two air receivers under the sleeper on the passenger's side, on an iron from the rail."""
    for x in (-0.60, -0.90):
        air_tank(p, x, 2.02, 2.56, 0.62)
    box(p, DARK, -0.95, -0.465, 2.26, 2.32, 0.715, 0.76)


def _coil_line(p, color, start, end, radius=0.07, turns=2):
    """A hose from start to end wound in a few wide coils."""
    a, b = V(start), V(end)
    side = (b - a).orthogonal().normalized()
    other = (b - a).normalized().cross(side)
    steps = turns * 5
    points = [a]
    for i in range(steps + 1):
        angle = math.tau * i / 5
        points.append(a.lerp(b, 0.08 + 0.84 * i / steps) + (side * math.cos(angle) + other * math.sin(angle)) * radius)
    points.append(b)
    lib.sweep(p, color, points, 0.026, n=3)


def _lines(p):
    """Air and electric lines from the back of the sleeper over a pole to their rest on the deck."""
    x_pole, y_pole = 0.22, 1.89
    pipe(p, HARDWARE, [(x_pole, y_pole, 1.045), (x_pole, y_pole, 2.14)], 0.025)
    box(p, DARK, x_pole - 0.18, x_pole + 0.18, y_pole - 0.022, y_pole + 0.022, 2.125, 2.16)
    box(p, DARK, x_pole - 0.19, x_pole + 0.19, SLEEPER_Y1 - 0.002, 1.83, 1.80, 1.90)
    for k, color in enumerate(AIR_LINES):
        x = x_pole - 0.17 + 0.17 * k
        lib.sweep(p, color, [(x, 1.82, 1.85), (x, 2.0, 1.94), (x, y_pole, 2.14)], 0.024, n=3)
        _coil_line(p, color, (x, y_pole + 0.01, 2.14), (x, y_pole + 0.01, 1.09))
    box(p, DARK, x_pole - 0.20, x_pole + 0.20, y_pole - 0.06, y_pole + 0.08, 1.04, 1.105)


def _rear_end(p):
    """The last cross member with its lamps and plate, and the mud flaps."""
    box(p, DARK, -0.52, 0.52, FRAME_END - 0.035, FRAME_END - 0.0005, 0.76, 0.94)
    for s in (-1, 1):
        for k in range(2):
            lamp(p, TAIL if k else AMBER, "y", FRAME_END + 0.021, 0.024, (s * (0.27 + 0.14 * k), 0.85), 0.065)
        mud_flap(p, s, FRAME_END + 0.009)
    slab_face(p, PLATE, fv.rect(-0.16, 0.16, 0.77, 0.93), lambda u, v: (u, FRAME_END + 0.009, v), (0, 1, 0), (0, -0.01, 0),
              [(CABIN, fv.rect(-0.12, 0.12, 0.83, 0.87))])


def _chassis(p):
    crosses = ((-3.475, 0.74, 0.79), (1.50, 0.93, 1.01), (2.70, 0.93, 1.01), (FRAME_END - 0.075, 0.76, 1.01))
    frame_rails(p, -3.53, FRAME_END, crosses)
    _bumper(p)
    _hood_irons(p)
    steer_axle(p, STEER_Y)
    _suspension(p)
    _exhaust(p, _engine_room(p))
    for s in (-1, 1):
        fuel_tank(p, s, -1.45, 0.75)
        _air_cleaner(p, s)
    for y in (-1.30, 1.55):                                           # the body mounts between the rails and the floor
        box(p, SPRING, -0.52, 0.52, y - 0.06, y + 0.06, RAIL_Z1 - 0.002, FLOOR - 0.078)
    _side_boxes(p)
    _air_system(p)
    box(p, STORE, -0.45, 0.45, 2.04, 3.05, 1.018, 1.047)          # the deck plate
    _lines(p)
    fifth_wheel(p, FIFTH_Y)
    _rear_end(p)


# ===== cab ========================================================================================================================
def _screen_y(z):
    """Where the windscreen's face is at height z."""
    return -1.602 + (z - 2.05) * 0.125


def _glass_side(p, s, x, outline):
    """A pane in a side wall, a thin closed sheet."""
    slab_face(p, GLASS, outline, lambda u, v: (s * x, u, v), (s, 0, 0), (-s * 0.006, 0, 0))


def _window_side(p, s, x, outline, hole):
    """A black frame with its pane in a side wall: outline and hole in (y, z)."""
    slab_face(p, BLK, outline, lambda u, v: (s * x, u, v), (s, 0, 0), (-s * 0.026, 0, 0), [(None, hole)])
    _glass_side(p, s, x - 0.01, kit.inset(hole, -0.008))


def _truck_door(p, s, side):
    """A flat cab door on an upright hinge at its front: skin with the stripe, card, window in its frame, pull and handle."""
    role = f"Door_F{side}"
    x = CAB_X - fv.DOOR_R
    pin(p, (s * x, DOOR_Y0, 0.0), "z", 1.196, 1.201)
    with p.part(role, pivot=(s * x, DOOR_Y0, 1.56), kind=HINGE, axis="z", limit=-72.0 * s):
        panel(p, s, DOOR_Y0, DOOR_Y1, 1.20, BELT, lean=0.042)
        hinge(p, "z", (s * x, DOOR_Y0, (1.20 + SHOULDER) / 2), fv.DOOR_R, SHOULDER - 1.20, (-0.27, 0.27), BODY, (0, -1, 0))
        outline = [(DOOR_Y0 + 0.001, BELT - 0.004), (DOOR_Y1, BELT - 0.004), (DOOR_Y1, 2.5998), (DOOR_Y0 + 0.0275, 2.5998)]
        hole = [(-1.40, BELT + 0.045), (-0.49, BELT + 0.045), (-0.49, 2.55), (-1.37, 2.55)]
        _window_side(p, s, CAB_X - 0.043, outline, hole)
        box(p, CABIN, s * (WALL_IN - 0.022), s * (WALL_IN + 0.001), DOOR_Y0 + 0.07, DOOR_Y1 - 0.07, 1.30, 1.92)
        box(p, HARDWARE, s * (CAB_X - 0.001), s * (CAB_X + 0.028), -0.64, -0.50, 1.74, 1.79)


def _seam_jamb(p, s, y0, y1, tie0, tie1):
    """The return behind a shut door's seam, tied to the wall beside it."""
    front = tie0 < y0 + 0.02
    near, far = (y0, y1) if front else (y1, y0)
    inner, lip = WALL_IN - 0.016, WALL_IN - 0.004
    edge = tie1 if front else tie0
    outline = [(inner, near), (WALL_IN + 0.0004, near), (WALL_IN + 0.0004, edge), (lip, edge), (lip, far), (inner, far)]
    plan_prism(p, BLK, [(s * x, y) for x, y in outline], 1.20, BELT - 0.0045)


def _cab_side(p, s):
    """The fixed bodywork round a door: sliver ahead, sill under, rear post, pillar and roof rail, grab handle and mirror."""
    panel(p, s, CAB_Y0, DOOR_Y0 - fv.DOOR_R - fv.GAP, 1.10, BELT, lean=0.042)
    panel(p, s, DOOR_Y1 + 0.003, CAB_Y1, 1.10, BELT, lean=0.042)
    box(p, BODY, s * WALL_IN, s * CAB_X, DOOR_Y0 - fv.DOOR_R - fv.GAP - EPS, DOOR_Y1 + 0.003 + EPS, 1.10, 1.197)
    outer = CAB_X - 0.042
    # the pillar, with a lip behind the door's window frame so that no daylight shows between them
    inner, lip = WALL_IN - 0.05, WALL_IN - 0.012
    rings = [[V((s * x, y, z)) for x, y in ((inner, _screen_y(z) - 0.012), (outer, _screen_y(z) - 0.012), (outer, back), (lip, back),
                                            (lip, back + 0.012), (inner, back + 0.012))]
             for z, back in ((BELT - 0.008, DOOR_Y0 - 0.002), (ROOF_IN + 0.002, DOOR_Y0 + 0.028))]
    kit.skin(p, rings, BODY)
    box(p, BODY, s * (WALL_IN - 0.05), s * outer, -1.468, CAB_Y1 + 0.001, 2.60, ROOF_IN + 0.001)
    box(p, BODY, s * (WALL_IN - 0.05), s * outer, DOOR_Y1 + 0.0024, CAB_Y1 + 0.001, BELT - 0.002, 2.601)
    _seam_jamb(p, s, -1.545, -1.45, -1.545, -1.53)
    _seam_jamb(p, s, -0.47, -0.39, -0.41, -0.39)
    pipe(p, HARDWARE, [(s * 1.165, -0.33, 1.40), (s * 1.215, -0.33, 1.45), (s * 1.215, -0.33, 2.28), (s * 1.12, -0.33, 2.36)], 0.022)
    _mirror(p, s)


def _mirror(p, s):
    """A tall west-coast mirror on two arms from the cab's front corner, with a round one under it."""
    pipe(p, HARDWARE, [(s * 1.12, -1.55, 2.50), (s * 1.43, -1.66, 2.50), (s * 1.43, -1.66, 2.40)], 0.024)
    pipe(p, HARDWARE, [(s * 1.14, -1.56, 1.86), (s * 1.43, -1.66, 1.82), (s * 1.43, -1.66, 1.92)], 0.024)
    box(p, HARDWARE, s * 1.35, s * 1.52, -1.70, -1.63, 1.90, 2.42)
    box(p, MIRROR_GLASS, s * 1.365, s * 1.505, -1.634, -1.626, 1.925, 2.395)
    dot(p, HARDWARE, "y", -1.70, -0.05, (s * 1.43, 1.77), 0.085, n=8)
    lamp(p, MIRROR_GLASS, "y", -1.636, 0.016, (s * 1.43, 1.77), 0.07)


def _windscreen(p):
    """A flat two-piece screen in black seals, upright to a narrow center post, with its wipers."""
    z0, z1 = 2.055, 2.655
    for s in (-1, 1):
        outline = [(s * 0.028, z0), (s * 1.065, z0), (s * 1.062, z1), (s * 0.028, z1)]
        hole = [(s * 0.065, z0 + 0.038), (s * 1.025, z0 + 0.038), (s * 1.02, z1 - 0.038), (s * 0.065, z1 - 0.038)]
        slab_face(p, BLK, outline, lambda u, v: (u, _screen_y(v), v), (0, -1, 0), (0, 0.028, 0), [(None, hole)])
        slab_face(p, GLASS, kit.inset(hole, -0.008), lambda u, v: (u, _screen_y(v) + 0.012, v), (0, -1, 0), (0, 0.006, 0))
        pipe(p, BLK, [(s * 0.62, -1.604, 2.052), (s * 0.52, _screen_y(2.12) - 0.018, 2.12), (s * 0.20, _screen_y(2.32) - 0.014, 2.32)],
             0.011, n=3)
    rings = [[(-0.03, _screen_y(z) - 0.01, z), (0.03, _screen_y(z) - 0.01, z), (0.03, _screen_y(z) + 0.05, z),
              (-0.03, _screen_y(z) + 0.05, z)] for z in (2.03, ROOF_IN + 0.002)]
    fv.hexa(p, BODY, *rings)


def _cab_front(p):
    """Firewall and cowl under the windscreen, with the dark kick panel of the footwell on the firewall's inner face."""
    box(p, BODY, -WALL_IN - 0.001, WALL_IN + 0.001, CAB_Y0 + 0.002, -1.55, 1.10, 2.02)
    box(p, CABIN, -WALL_IN + EPS, WALL_IN - EPS, -1.551, -1.544, FLOOR - 0.001, 1.842)
    side_prism(p, BODY, [(CAB_Y0 - 0.0002, 2.0), (CAB_Y0 - 0.0002, 2.052), (-1.56, 2.062), (-1.549, 2.0)], -WALL_IN - 0.012,
               WALL_IN + 0.012)


def _cab_roof(p):
    """The day cab's roof, sun visor, five amber lamps and two air horns."""
    low = [(-1.128, -1.535), (1.128, -1.535), (1.128, CAB_Y1 + 0.004), (-1.128, CAB_Y1 + 0.004)]
    high = [(-1.06, -1.46), (1.06, -1.46), (1.06, CAB_Y1 + 0.004), (-1.06, CAB_Y1 + 0.004)]
    fv.hexa(p, BODY, [(x, y, ROOF_IN) for x, y in low], [(x, y, ROOF_OUT) for x, y in high])
    side_prism(p, BODY, [(-1.80, 2.615), (-1.50, 2.685), (-1.49, 2.735), (-1.80, 2.65)], -1.12, 1.12)
    for x in (-0.86, -0.43, 0.0, 0.43, 0.86):
        side_prism(p, AMBER, [(-1.47, 2.735), (-1.37, 2.735), (-1.39, 2.80), (-1.45, 2.80)], x - 0.045, x + 0.045)
    for s, long_ in ((-1, 0.0), (1, 0.10)):
        x = s * 0.33
        turned(p, HORN, "y", [(-1.34 + long_, 0.08), (-0.72, 0.028)], (x, 2.845), n=6)
        lamp(p, VOIDS, "y", -1.35 + long_, -0.016, (x, 2.845), 0.062, n=6)
        box(p, HORN, x - 0.022, x + 0.022, -1.02, -0.92, ROOF_OUT - 0.002, 2.83)


# ===== sleeper ====================================================================================================================
def _sleeper_side(p, s):
    """A side wall with its window and its hatch opening, the rounded rear corner and a marker lamp."""
    y0, y1 = CAB_Y1 - 0.001, SLEEPER_Y1 - 0.06
    a, b = HATCH_Y[0] - fv.LID_R - fv.GAP, HATCH_Y[1] + fv.GAP
    panel(p, s, y0, a, 1.10, 2.30, inside=LINER)
    panel(p, s, b, y1, 1.10, 2.30, inside=LINER)
    panel(p, s, a - EPS, b + EPS, 1.10, HATCH_Z[0] - fv.GAP, inside=LINER)
    panel(p, s, a - EPS, b + EPS, HATCH_Z[1] + fv.GAP, 2.30 + EPS, inside=LINER)
    wall(p, s, y0, 0.30, 2.30 - EPS, 2.85)
    wall(p, s, 0.90, y1, 2.30 - EPS, 2.85)
    wall(p, s, y0, y1, 2.85 - EPS, SLEEPER_OUT - 0.03)
    corner = [(s * WALL_IN, y1 - EPS), (s * CAB_X, y1 - EPS), (s * (CAB_X - 0.06), SLEEPER_Y1), (s * WALL_IN, SLEEPER_Y1)]
    plan_prism(p, BODY, corner, 1.10, SLEEPER_OUT - 0.031)
    outline = [(0.295, 2.295), (0.905, 2.295), (0.905, 2.855), (0.295, 2.855)]
    hole = [(0.36, 2.36), (0.84, 2.36), (0.84, 2.79), (0.36, 2.79)]
    _window_side(p, s, CAB_X - 0.02, outline, hole)
    box(p, AMBER, s * (CAB_X - 0.001), s * (CAB_X + 0.02), 1.52, 1.66, 3.40, 3.45)


def _sleeper_shell(p):
    back = [[(x, y, z) for x, y in ((-WALL_IN - 0.001, SLEEPER_Y1 - 0.06), (WALL_IN + 0.001, SLEEPER_Y1 - 0.06),
                                   (WALL_IN + 0.001, SLEEPER_Y1 - 0.0002), (-WALL_IN - 0.001, SLEEPER_Y1 - 0.0002))]
            for z in (1.10, SLEEPER_OUT - 0.03)]
    faceted(p, back, lambda i, k: LINER if k == 0 else BODY)
    low = [(-CAB_X, CAB_Y1 - 0.003), (CAB_X, CAB_Y1 - 0.003), (CAB_X, SLEEPER_Y1 - 0.05), (CAB_X - 0.06, SLEEPER_Y1),
           (-CAB_X + 0.06, SLEEPER_Y1), (-CAB_X, SLEEPER_Y1 - 0.05)]
    high = [(x * 0.95, min(y, SLEEPER_Y1 - 0.04)) for x, y in low]
    plan_prism(p, BODY, low, SLEEPER_IN, SLEEPER_OUT - 0.025)
    fv.hexa(p, BODY, [(x, y, SLEEPER_OUT - 0.026) for x, y in low], [(x, y, SLEEPER_OUT) for x, y in high])
    for s in (-1, 1):
        _sleeper_side(p, s)


def _fairing_ring(y, z0, z1, half):
    """A section of the fairing: flat bottom, chamfered top corners and, between them, the skylight's four edges."""
    cut = min(0.14, (z1 - z0) * 0.45)
    top = [(half - cut, z1), (0.56, z1), (0.51, z1), (-0.51, z1), (-0.56, z1), (cut - half, z1)]
    return [V((x, y, z)) for x, z in [(-half, z0), (half, z0), (half, z1 - cut)] + top + [(-half, z1 - cut)]]


def _fairing_front(p, rings):
    """The fairing's slope: one closed shell with the skylight's opening in it, lined, that runs back into the sleeper. The black
    seal round the opening is color in the surface. Returns the lower and upper height of the opening."""
    bm = bmesh.new()
    rows = [[bm.verts.new(q) for q in ring] for ring in rings]
    faces = []
    for i, (a, b) in enumerate(zip(rows, rows[1:])):
        for k in range(len(a)):
            if (i, k) != (3, 5):
                seal = i in (2, 3, 4) and k in (4, 5, 6)
                faces.append((bm.faces.new((a[k], a[(k + 1) % len(a)], b[(k + 1) % len(b)], b[k])), BLK if seal else BODY))
    low, high = rows[3], rows[4]
    rim = [low[5], low[6], high[6], high[5]]
    back = [bm.verts.new((v.co.x, rows[-1][0].co.y, v.co.z)) for v in rim]
    faces.extend((bm.faces.new((rim[k], rim[(k + 1) % 4], back[(k + 1) % 4], back[k])), LINER) for k in range(4))
    r, (a, b, c, d) = rows[-1], back
    around = ((r[0], r[1], a, b), (r[1], r[2], r[3], d, a), (r[3], r[4], r[5], r[6], r[7], r[8], c, d), (r[8], r[9], r[0], b, c))
    faces.extend((bm.faces.new(corners), BODY) for corners in around)
    faces.append((bm.faces.new(rows[0]), BODY))
    opening = (low[5].co.y, low[5].co.z), (high[5].co.y, high[5].co.z)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    kit._pour(p, faces)
    bm.free()
    return opening


def _skylight(p, low, high):
    """The pane just inside the opening, its edges bedded in the lining."""
    (y0, z0), (y1, z1) = low, high
    slab_face(p, GLASS, fv.rect(-0.513, 0.513, z0 - 0.003, z1 + 0.003),
              lambda u, v: (u, y0 + (v - z0) * (y1 - y0) / (z1 - z0) + 0.012, v), (0, -1, 0), (0, 0.006, 0))


def _front_wall_of_sleeper(p, z0, z1):
    """The sleeper's wall ahead above the cab's roof, paint outside and lining inside, open behind the skylight (z0..z1 high) with
    a lined reveal."""
    half, low, high = 0.52, z0 - 0.01, z1 + 0.01
    for color, y0, y1, x, bottom, top in ((BODY, CAB_Y1 - 0.002, CAB_Y1 + 0.045, WALL_IN + 0.001, ROOF_IN + 0.04, SLEEPER_IN + 0.002),
                                          (LINER, CAB_Y1 + 0.044, CAB_Y1 + 0.055, WALL_IN, ROOF_IN, SLEEPER_IN - 0.014)):
        box(p, color, -x, x, y0, y1, bottom, low)
        box(p, color, -x, x, y0, y1, high, top)
        for s in (-1, 1):
            box(p, color, s * half, s * x, y0, y1, low - EPS, high + EPS)
    y0, y1 = CAB_Y1, CAB_Y1 + 0.0555
    box(p, LINER, -half - 0.001, half + 0.001, y0, y1, low - 0.001, z0)
    box(p, LINER, -half - 0.001, half + 0.001, y0, y1, z1, high + 0.001)
    for s in (-1, 1):
        box(p, LINER, s * 0.51, s * (half + 0.001), y0, y1, z0 - EPS, z1 + EPS)


def _fairing(p):
    """The roof fairing: a slope up from the day cab's roof with a skylight in its face, and a cap over the sleeper."""
    foot, head = (-0.45, 3.22, 1.02), (-0.20, 3.55, 1.09)
    seals = [tuple(a + (b - a) * f for a, b in zip(foot, head)) for f in (0.14, 0.24, 0.80, 0.90)]
    front = [(-0.70, 2.81, 0.90), foot] + seals + [head, (CAB_Y1 + 0.001, 3.76, 1.12)]
    low, high = _fairing_front(p, [_fairing_ring(y, ROOF_OUT - 0.002, top, half) for y, top, half in front])
    _skylight(p, low, high)
    _front_wall_of_sleeper(p, low[1], high[1])
    cap = ((CAB_Y1 - 0.001, 3.76, 1.12), (0.35, 3.89, 1.12), (0.85, 3.90, 1.12), (1.45, 3.85, 1.10), (1.77, 3.76, 1.07))
    rings = [_fairing_ring(y, SLEEPER_OUT - 0.002, top, half) for y, top, half in cap]
    kit.skin(p, [ring[:4] + ring[-2:] for ring in rings], BODY)


def _hatches(p):
    """The side boxes' doors, each hinged at its front edge, with the compartment's marker behind."""
    for s, side in SIDES:
        role, x = f"Hatch_{side}", CAB_X - fv.LID_R
        pivot = (s * x, HATCH_Y[0], (HATCH_Z[0] + HATCH_Z[1]) / 2)
        pin(p, pivot, "z", HATCH_Z[0] - 0.004, HATCH_Z[0] + 0.001)
        with p.part(role, pivot=pivot, kind=HINGE, axis="z", limit=-92.0 * s):
            panel(p, s, HATCH_Y[0], HATCH_Y[1] - 0.001, HATCH_Z[0], HATCH_Z[1], x_in=CAB_X - 0.035)
            hinge(p, "z", pivot, fv.LID_R, HATCH_Z[1] - HATCH_Z[0], (), BODY, (0, -1, 0))
            box(p, HARDWARE, s * (CAB_X - 0.001), s * (CAB_X + 0.022), HATCH_Y[1] - 0.12, HATCH_Y[1] - 0.05, 1.64, 1.67)
        fv.mark(p, CARGO, f"Cargo_{1 if s > 0 else 2}", (s * 0.84, 1.357, BOX_FLOOR), (0.52, 0.71, 0.44))
    _hatch_boxes(p)


def _hatch_boxes(p):
    """A storage box behind each hatch, under the bunk: one floor, ceiling, front wall and back wall from hatch to hatch, each sunk
    into the wall panels, and a partition in the middle."""
    x, y0, y1 = WALL_IN + 0.0002, BOX_Y[0], BOX_Y[1]
    low, high = BOX_FLOOR, BOX_TOP
    box(p, STORE, -x, x, y0, y1, FLOOR - 0.001, low)                    # on the sleeper's floor
    box(p, STORE, -x, x, y0, y1, high, 1.7005)                          # up into the bunk
    for a, b in ((y0, y0 + BOX_WALL), (y1 - BOX_WALL, y1)):
        box(p, STORE, -x, x, a, b, low - EPS, high + EPS)
    box(p, STORE, -BOX_WALL / 2, BOX_WALL / 2, y0 + BOX_WALL - EPS, y1 - BOX_WALL + EPS, low - EPS, high + EPS)


# ===== inside =====================================================================================================================
def _gauges(x, z, radius, turn):
    """"The marks of one round gauge on a dash panel: white face and a red needle."""
    a, side = math.radians(turn), radius * 0.09
    tip = (x + radius * 0.8 * math.cos(a), z + radius * 0.8 * math.sin(a))
    return [(DIAL, lib.circle(6, radius * 1.1, x, z)),
            (NEEDLE, [(x + side * math.sin(a), z - side * math.cos(a)), tip, (x - side * math.sin(a), z + side * math.cos(a))])]


def _panel_of_gauges(p, x0, x1, gauges):
    """A dark instrument panel on the dash face with its gauges painted into it."""
    marks = [mark for gauge in gauges for mark in _gauges(*gauge)]
    slab_face(p, PANEL, fv.rect(x0, x1, 1.86, 2.045), lambda u, v: (u, -1.348, v), (0, 1, 0), (0, -0.014, 0), marks)


def _dash(p):
    """A wide dash: the driver's gauges under a brow, and the glove box."""
    y0, y1, z0, z1 = -1.555, -1.36, 1.84, 2.055
    g0, g1 = -0.78, -0.44
    box(p, CABIN, -1.06, g0 - 0.012, y0, y1, z0, z1)
    box(p, CABIN, g1 + 0.012, 1.06, y0, y1, z0, z1)
    box(p, CABIN, g0 - 0.02, g1 + 0.02, y0, y1, z0 + 0.15, z1 - 0.001)
    box(p, CABIN, g0 - 0.02, g1 + 0.02, y0, y1, z0 + 0.001, z0 + 0.035)
    box(p, VOIDS, g0 - 0.018, g1 + 0.018, y0 - 0.001, y0 + 0.012, z0 + 0.03, z0 + 0.155)
    _panel_of_gauges(p, 0.27, 0.87, ((0.44, 1.955, 0.06, 120), (0.60, 1.955, 0.06, 70), (0.75, 1.95, 0.035, 60)))
    box(p, CABIN, 0.26, 0.88, y1 - 0.005, -1.315, 2.04, 2.075)
    box(p, CABIN, -0.20, 0.18, y0, -1.38, FLOOR - 0.002, z0 + 0.002)
    pivot = ((g0 + g1) / 2, y1 + 0.011, z0 + 0.03)
    for end in (-1, 1):
        pin(p, pivot, "x", pivot[0] + end * 0.149, pivot[0] + end * 0.162, half=0.004)
        box(p, CABIN, pivot[0] + end * 0.154, pivot[0] + end * 0.162, y1 - 0.001, pivot[1] + 0.003, pivot[2] - 0.003, pivot[2] + 0.003)
    with p.part("GloveBox", pivot=pivot, kind=HINGE, axis="x", limit=-80.0):
        hinge(p, "x", pivot, 0.006, 0.30, (), CABIN, (0, 0, -1))
        box(p, CABIN, g0 - 0.008, g1 + 0.008, y1 + 0.005, y1 + 0.017, pivot[2], z0 + 0.16)
        box(p, HARDWARE, pivot[0] - 0.04, pivot[0] + 0.04, y1 + 0.016, y1 + 0.028, z0 + 0.12, z0 + 0.14)
    fv.mark(p, CARGO, "Glove_1", (pivot[0], -1.45, z0 + 0.035), (0.30, 0.17, 0.10))


def _controls(p):
    """A big flat steering wheel on its column, three pedals and a tall gear lever."""
    center = V((HIP[0], -1.12, 2.06))
    lean = math.radians(58)
    across, up = V((1, 0, 0)), V((0, -math.sin(lean), math.cos(lean)))
    ring = [center + (across * math.cos(math.tau * k / 10) + up * math.sin(math.tau * k / 10)) * 0.235 for k in range(10)]
    lib.sweep(p, GRIP, ring, 0.021, n=3, closed=True)
    pipe(p, GRIP, [center - across * 0.232, center + across * 0.232], 0.016)
    pipe(p, GRIP, [center - up * 0.005, center - up * 0.232], 0.016)
    pipe(p, GRIP, [center - (up.cross(across)) * 0.03, center + up.cross(across) * 0.03], 0.065, n=6)
    pipe(p, DARK, [center, (HIP[0], -1.37, 1.90)], 0.045)
    for dx, wide in ((0.10, 0.08), (-0.02, 0.07), (-0.12, 0.05)):
        box(p, RUBBER, HIP[0] + dx - wide / 2, HIP[0] + dx + wide / 2, -1.5525, -1.49, FLOOR + 0.04, FLOOR + 0.13)
    lib.lathe(p, RUBBER, [(FLOOR - 0.002, 0.085), (FLOOR + 0.14, 0.025)], centre=(0.12, -0.98), n=6)
    pipe(p, HARDWARE, [(0.12, -0.98, FLOOR + 0.12), (0.14, -0.94, 1.66), (0.17, -0.86, 1.93)], 0.022)
    lib.lathe(p, GRIP, [(1.90, 0.025), (1.95, 0.048), (2.01, 0.025)], centre=(0.172, -0.855), n=6)


def _air_seat(p, s):
    """An air-ride seat: base plate, bellows, cushion, tall back with headrest and two armrests."""
    x, y, z = s * HIP[0], HIP[1], HIP[2]
    seat = z - fv.CUSHION_DROP
    box(p, DARK, x - 0.22, x + 0.22, y - 0.22, y + 0.22, FLOOR - 0.002, FLOOR + 0.04)
    box(p, SPRING, x - 0.17, x + 0.17, y - 0.17, y + 0.17, FLOOR + 0.038, seat - 0.10)
    side_prism(p, CUSHION, [(y - 0.29, seat - 0.105), (y - 0.29, seat - 0.02), (y - 0.20, seat), (y + 0.22, seat),
                            (y + 0.22, seat - 0.105)],
               x - 0.28, x + 0.28)
    fv.seat_back(p, x, y, z, 0.50, 0.55, 0.86)
    for way in (-1, 1):
        box(p, CABIN, x + way * 0.245, x + way * 0.315, y - 0.10, y + 0.26, z + 0.15, z + 0.21)
    fv.seat_mark(p, 1 if s > 0 else 2, (x, y, z))


def _curtain(p, s):
    """A curtain gathered and tied back at one side, between the seats and the sleeper."""
    front = [(0.93, -0.05), (0.977, 0.0), (1.024, -0.05), (1.07, -0.05), (WALL_IN + 0.001, 0.0)]
    outline = [(s * x, y) for x, y in front] + [(s * x, y + 0.035) for x, y in reversed(front)]
    plan_prism(p, CURTAIN, outline, 1.30, 2.652)
    box(p, TIE, s * 0.92, s * (WALL_IN + 0.0005), -0.06, 0.045, 1.90, 1.96)


def _liners(p):
    """The floor and the headliners; the sleeper's walls are lined by their own inner faces."""
    box(p, CABIN, -WALL_IN + EPS, WALL_IN - EPS, -1.552, SLEEPER_Y1 - 0.058, 1.102, FLOOR)   # down to the skirt's edge
    box(p, LINER, -1.062, 1.062, -1.47, CAB_Y1 - 0.001, ROOF_IN - 0.014, ROOF_IN + 0.001)
    box(p, LINER, -WALL_IN, WALL_IN, 0.0, SLEEPER_Y1 - 0.058, SLEEPER_IN - 0.015, SLEEPER_IN + 0.001)


def _bunk(p):
    """The bunk across the back with its compartment under it, mattress, pillow and blanket."""
    box(p, FRAME_WOOD, -WALL_IN - 0.0006, WALL_IN + 0.0006, 0.97, 0.992, FLOOR - 0.001, 1.701)
    box(p, DOOR_WOOD, -WALL_IN - 0.0004, WALL_IN + 0.0004, 0.968, SLEEPER_Y1 - 0.071, 1.70, 1.732)
    box(p, DOOR_WOOD, -0.50, 0.50, 0.958, 0.971, 1.33, 1.63)              # the front of the compartment under it
    side_prism(p, MATTRESS, [(0.975, 1.731), (0.975, 1.84), (1.01, 1.87), (1.72, 1.87), (1.72, 1.731)], -1.095, 1.095)
    side_prism(p, BLANKET, [(0.955, 1.74), (0.955, 1.862), (0.99, 1.898), (1.725, 1.898), (1.725, 1.869), (1.003, 1.869),
                                  (0.976, 1.845), (0.976, 1.74)], -1.10, 0.52)
    side_prism(p, MATTRESS, [(0.99, 1.897), (0.99, 1.92), (1.72, 1.92), (1.72, 1.897)], 0.30, 0.519)
    front_prism(p, PILLOW, [(0.60, 1.869), (1.05, 1.869), (1.08, 1.91), (1.03, 1.98), (0.62, 1.98), (0.57, 1.91)], 1.08, 1.62)
    fv.mark(p, SLOTS, "Bunk_1", (0.0, 1.35, 1.90), (2.10, 0.75, 0.60))


def _cupboard(p):
    """An upper cupboard over the bunk with a shelf and two doors."""
    y0, y1, z0, z1 = 1.40, SLEEPER_Y1 - 0.071, 2.75, 3.25
    for low, high in ((z0 - 0.022, z0), (z1, z1 + 0.022)):
        box(p, FRAME_WOOD, -WALL_IN - 0.0005, WALL_IN + 0.0005, y0 - 0.006, y1 + 0.001, low, high)
    for x0, x1 in ((-WALL_IN - 0.001, -1.102), (1.102, WALL_IN + 0.001)):
        box(p, FRAME_WOOD, x0, x1, y0 + 0.014, y1 + 0.0005, z0 - 0.001, z1 + 0.001)
    box(p, DOOR_WOOD, -1.1025, 1.1025, y0 + 0.05, y1 + 0.0008, 2.99, 3.01)
    radius = 0.011
    for n, s in ((1, 1), (2, -1)):
        role, pivot = f"CabinetDoor_{n}", (s * 1.09, y0, (z0 + z1) / 2)
        pin(p, pivot, "z", z0 - 0.001, z0 + 0.005)
        with p.part(role, pivot=pivot, kind=HINGE, axis="z", limit=88.0 * s):
            hinge(p, "z", pivot, radius, z1 - z0 - 0.008, (), DOOR_WOOD, (s, 0, 0))
            box(p, DOOR_WOOD, s * 0.004, s * 1.0885, y0 - radius, y0 + radius - 0.001, z0 + 0.004, z1 - 0.004)
            box(p, HARDWARE, s * 0.05, s * 0.08, y0 - radius - 0.022, y0 - radius + 0.001, 2.92, 3.08)
    fv.mark(p, CARGO, "Cargo_3", (0.0, 1.57, z0), (2.0, 0.30, 0.22))


def _interior(p):
    _liners(p)
    with fv.tag(p, "cabin"):
        _dash(p)
        _controls(p)
        for s in (-1, 1):
            _air_seat(p, s)
            _curtain(p, s)
        pipe(p, HARDWARE, [(-WALL_IN, -0.01, 2.645), (WALL_IN, -0.01, 2.645)], 0.012, n=6)
        _bunk(p)
        _cupboard(p)


# ===== the tractor ================================================================================================================
class _Truck(props_lib.Prop):
    """A prop whose seat slots also say which way they face."""

    def _place_slots(self, obj, coll, pre, reg):
        super()._place_slots(obj, coll, pre, reg)
        for seat in fv.FACTS[self.name].get("seats", []):
            reg["slots"][seat["name"]]["facing"] = seat["facing"]


def _wheels(p):
    for s, side in SIDES:
        steer_wheel(p, f"Wheel_F{side}", s, STEER_Y)
        dual_wheels(p, f"Wheel_M{side}", s, DRIVE_Y[0])
        dual_wheels(p, f"Wheel_R{side}", s, DRIVE_Y[1])


def semi_truck(name="RS_SemiTruck_01"):
    """A long-nose American highway tractor with a high-roof sleeper.

    Color sections (swatch: section name): cloth_red: Body; paint_white: Stripe; metal_galv: Bumper and grille; office_grey: Fuel
    tanks; siding_grey: Stacks and air cleaners; beard_grey: Rims and hubs; hair_grey: Mirrors and handles; concrete: Intake
    pipes; rock: Air horns; grey_cat: Boxes and deck plate; metal_dark: Frame and fifth wheel; black_c: Springs and air tanks;
    black: Window seals; shadow: Vents and slots; rubber: Tires; rubber_b: Hoses and mud flaps; clear_glass: Windows; glass:
    Mirror glass; office_dark: Cab trim; fabric_grey: Seats; enamel_cream: Headliner and linings; screen:
    Instrument panels; black_b: Steering wheel; fabric_mustard: Curtains; leather_brown: Curtain ties; orange_cat: Marker lamps;
    paint_yellow: Headlamps; label_red: Tail lamps; flannel: Gauge needles; label_white: License plates; paper: Gauge faces;
    egg_white: Filters and coolant tank; grey_suit: Engine block; fur_grey: Engine head; gold: Valve covers; rust: Exhaust
    manifold; wood_grey: Turbo and alternator; book_blue: Engine fan; cap_red: Emergency air line; label_blue: Service air line;
    shoe_black: Electric line; wood_light: Cabinet frame; wood_dark: Cabinet doors; linen: Mattress; fabric_blue: Blanket;
    porcelain: Pillow.
    """
    fv.FACTS[name] = {"tags": {}}
    p = _Truck(name)
    _wheels(p)
    _chassis(p)
    _hood(p)
    _cab_front(p)
    _windscreen(p)
    _cab_roof(p)
    for s, side in SIDES:
        _cab_side(p, s)
        _truck_door(p, s, side)
    _sleeper_shell(p)
    _fairing(p)
    _hatches(p)
    _interior(p)
    fv.mark(p, SLOTS, "FifthWheel", (0.0, FIFTH_Y, FIFTH_TOP), (0.96, 0.96, 0.10))
    return p


MODELS = {"RS_SemiTruck_01": semi_truck}


if __name__ == "__main__":
    lib.run(MODELS, "Roadside")
