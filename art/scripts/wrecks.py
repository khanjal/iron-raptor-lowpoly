"""What has happened to a damaged building: the openings, roof and porch it changes, and what lies about it.

buildings.py sets ACTIVE to the building's plan before building its damaged variant; the shared helpers (walls, windows, doors, roofs,
porches) and a few buildings read it, and the plan's `extras` add the debris and rust afterwards. Every piece rests on the ground or on
the building, and every hole is a real opening.
"""

import math
import random

import props_lib
from shapes import CLEAR_GLASS, METAL_DARK, RUST, WOOD_GREY, hull, prism_x, prism_y

ACTIVE = {}

rod = props_lib.rod
PLANK = "wood_grey"


def plan_for(name):
    """The plan of one building (a copy that can be read freely); empty when the building has none."""
    import wreck_plans                      # here: the plans use the helpers of this module
    return dict(wreck_plans.PLANS.get(name, {}))


# ===== windows and doors ========================================================================================
def boards(p, at, off, sill, w, h, t):
    """Three rough planks nailed across an opening, the lowest askew, with gaps between them."""
    for k, (lift, skew) in enumerate(((0.2, -0.08), (0.52, 0.04), (0.82, 0.1))):
        z = sill + h * lift
        rod(p, PLANK, at(off - 0.09, t + 0.075 + 0.004 * k, z - skew), at(off + w + 0.09, t + 0.075 + 0.004 * k, z + skew), h * 0.17, 0.045)


def shards(p, at, out, off, sill, w, h, t):
    """What is left of a pane: two jagged triangles of glass still in the frame, and one glazing bar hanging."""
    face = t - 0.065
    p.poly(CLEAR_GLASS, [at(off, face, sill), at(off + w * 0.62, face, sill), at(off, face, sill + h * 0.55)], facing=out)
    p.poly(CLEAR_GLASS, [at(off + w, face, sill + h), at(off + w * 0.45, face, sill + h), at(off + w, face, sill + h * 0.4)], facing=out)
    rod(p, METAL_DARK, at(off + w * 0.5, face + 0.01, sill + h), at(off + w * 0.2, face + 0.01, sill + h * 0.35), 0.05, 0.02)


def hanging_leaf(p, at, colour, off, w, h, t, lean=11.0):
    """A door off its top hinge: it rests on its bottom corners in front of the frame, sagging across the opening."""
    a = math.radians(lean)
    base = w * math.sin(a)

    def spot(u, z, out):
        return at(off + 0.05 + u * math.cos(a) + z * math.sin(a), out, base - u * math.sin(a) + z * math.cos(a))

    leaf = (w - 0.1, h - 0.12)
    hull(p, colour, [spot(u, z, t + out) for u in (0.0, leaf[0]) for z in (0.0, leaf[1]) for out in (0.035, 0.095)])
    for z in (leaf[1] * 0.2, leaf[1] * 0.75):
        rod(p, METAL_DARK, spot(0.02, z, t + 0.1), spot(leaf[0] * 0.6, z, t + 0.1), 0.07, 0.015)


# ===== roofs ====================================================================================================
def slope_piece(p, colour, prism, eave, ridge, spans, thick, lift=0.0):
    """Part of a roof slope from fraction t0 to t1 of the way up (eave and ridge are (across, z)), from u0 to u1 along the ridge."""
    (u0, u1), (t0, t1) = spans

    def at(t, drop):
        return (eave[0] + (ridge[0] - eave[0]) * t, eave[1] + (ridge[1] - eave[1]) * t + lift - drop)

    prism(p, colour, [at(t0, 0), at(t1, 0), at(t1, thick), at(t0, thick)], u0, u1)


def holed_slope(p, colour, prism, eave, ridge, run, hole, thick):
    """A roof slope with a hole in it: the slab round the hole, the bare rafters across it, a sheet hanging in and one torn up."""
    u0, u1, t0, t1 = hole
    for spans in ((run[0], u0), (0.0, 1.0)), ((u1, run[1]), (0.0, 1.0)), ((u0, u1), (0.0, t0)), ((u0, u1), (t1, 1.0)):
        slope_piece(p, colour, prism, eave, ridge, spans, thick)
    count = max(int((u1 - u0) / 0.9), 2)
    for i in range(count):
        u = u0 + (u1 - u0) * (i + 0.6) / count
        top = t1 + 0.04 if i != count // 2 else t0 + (t1 - t0) * 0.55        # one rafter is snapped
        slope_piece(p, WOOD_GREY, prism, eave, ridge, ((u - 0.07, u + 0.07), (t0 - 0.04, top)), thick * 0.7, lift=-0.025)

    def at(t, rise):
        return (eave[0] + (ridge[0] - eave[0]) * t, eave[1] + (ridge[1] - eave[1]) * t + rise)

    fall = min((u1 - u0) * 0.35, 1.4)
    for edge, mid, rise, ua, ub in ((t1 + 0.03, t1 - (t1 - t0) * 0.35, -fall, 0.08, 0.42), (t0 - 0.03, t0 + (t1 - t0) * 0.25, fall * 0.55, 0.55, 0.92)):
        prism(p, colour, [at(edge, -0.02), at(mid, rise), at(mid, rise - 0.05), at(edge, -0.09)], u0 + (u1 - u0) * ua, u0 + (u1 - u0) * ub)


def rust_on_slope(p, prism, eave, ridge, patches):
    """Rust stains lying on a metal roof slope; each is (u0, u1, t0, t1)."""
    for u0, u1, t0, t1 in patches:
        slope_piece(p, RUST, prism, eave, ridge, ((u0, u1), (t0, t1)), 0.05, lift=0.008)


def rust_on_wall(p, plan_, side, patches, thick):
    """Rust stains on a metal wall; each is (offset, width, bottom, height)."""
    from bldg_parts import face
    at, size, _ = face(plan_, side)
    for off, w, z, h in patches:
        p.box(RUST, at(off + w / 2, thick / 2 + 0.002, z + h / 2), size(w, 0.012, h))


# ===== porch ====================================================================================================
def sagging_porch(p, x0, x1, y_wall, depth, posts, eave_z, trim, roof, drop):
    """A porch whose right end has given way: the roof and beam slope down to a short, leaning post."""
    y_out = y_wall - depth

    def low(x):
        return drop * min(max((x - x0) / (x1 - x0), 0.0), 1.0)

    p.box(WOOD_GREY, ((x0 + x1) / 2, (y_wall + y_out) / 2, 0.125), (x1 - x0, depth, 0.25))
    for n, x in enumerate(posts):
        foot = 0.35 if n == len(posts) - 1 else 0.0
        rod(p, trim, (x + foot, y_out + 0.18, 0.2), (x, y_out + 0.18, eave_z - low(x)), 0.18, 0.18)
    hull(p, roof, [(x, y, z - low(x)) for x in (x0 - 0.2, x1 + 0.2) for y, z in
                   ((y_out - 0.2, eave_z - 0.08), (y_out - 0.2, eave_z + 0.08), (y_wall - 0.02, eave_z + 0.42), (y_wall - 0.02, eave_z + 0.26))])
    rod(p, trim, (x0 + 0.05, y_out + 0.18, eave_z - 0.04), (x1 - 0.05, y_out + 0.18, eave_z - 0.04 - drop), 0.16, 0.12)


# ===== debris ===================================================================================================
def heap(p, plan_, side, u, half, high, reach, colour, seed, thick=0.25):
    """Fallen stuff banked against a wall: a low mound on the ground with planks and blocks lying in it, one plank still leaning."""
    from bldg_parts import face
    at, _, _ = face(plan_, side)
    rng = random.Random(seed)  # NOSONAR: seeded modelling variation
    t = thick / 2 - 0.02
    z = -plan_.z0
    hull(p, colour, [at(u - half, t, z), at(u + half, t, z), at(u - half * 0.6, t + reach, z), at(u + half * 0.5, t + reach * 1.15, z),
                     at(u - half * 0.3, t, z + high), at(u + half * 0.35, t, z + high * 0.75), at(u, t + reach * 0.45, z + high * 0.6)])
    for i in range(4):                                                      # planks: one end down in the mound, both inside its footprint
        a, b = u + rng.uniform(-half * 0.55, 0.0), rng.uniform(0.3, half * 0.45 + 0.3)
        rod(p, PLANK if i % 3 else colour, at(a, t + rng.uniform(0.05, reach * 0.8), z + 0.03), at(a + b, t + rng.uniform(0.05, reach * 0.8), z + rng.uniform(0.15, high)),
            0.16, 0.05)
    for i in range(5):                                                      # blocks straddling the front edge of the mound
        cu, out = u + rng.uniform(-half * 0.5, half * 0.4), t + rng.uniform(reach * 0.85, reach * 1.02)
        s = rng.uniform(0.16, 0.32)
        p.box(colour, at(cu, out, z + s * 0.35), (s * 1.3, s, s * 0.7), rot=(0, 0, rng.uniform(0, 90)))
    rod(p, PLANK, at(u + half * 0.4, t + reach, z + 0.03), at(u + half * 0.6, t + 0.02, z + high * 2.1), 0.2, 0.06)
