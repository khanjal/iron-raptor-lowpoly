"""Build any four-legged animal from a species description, in one of two styles, on the shared quadruped rig.

    import quadruped_builder, species
    quadruped_builder.build(species.SPECIES["cow"], style="smooth")      # our own, rounded
    quadruped_builder.build(species.SPECIES["cow"], style="faceted")     # the Quaternius-style, hard facets

A part can be one choice of an option (the buck's antler sets): it stays a mesh of its own, skinned like the rest, instead of being joined into the
animal, so the browser shows one choice at a time and a game can hide all but one (common.describe lists them; see Context.make).

A species (species.py) lists cross-sections for the body and the neck-and-head, a profile for the front and hind
legs, the tail, a colour function and an optional extras(ctx) hook for udders, horns, manes and the like. The
builder lofts them, skins each part to the right bones and derives the skeleton from the same numbers, so every
animal gets the identical bone names and hierarchy (quadruped_rig.py) and the walk and idle clips apply to it.

Styles, from studying the Quaternius farm pack (about 300-400 verts, quads, hard facets, 2-3 flat colours):
    faceted  8-sided body, 6-sided head, 5-sided legs, no subdivision, flat shaded      ~500-900 tris
    smooth   12-sided body, subdivided once or twice, smooth shaded                      ~2000-4500 tris
"""

import importlib
import math

import bmesh
import bpy
from mathutils import Vector, noise

import common
import leg_weld
import quadruped_rig

LAST_PARTS = {}                  # the parts of the last animal built (see the end of build)
LAST_OPTIONS = {}                # of those, the option choices: part name -> (group, choice, default)

STYLES = {
    "faceted": {"body_n": 8, "head_n": 6, "leg_n": 5, "tail_n": 4, "sub_body": 0, "sub": 0, "smooth": False},
    "smooth": {"body_n": 12, "head_n": 10, "leg_n": 6, "tail_n": 5, "sub_body": 2, "sub": 1, "smooth": True},
}


class Context:
    """What a species' extras() hook is given."""

    def __init__(self, name, coll, rig, style, parts, options=None):
        self.name, self.coll, self.rig, self.style, self._parts = name, coll, rig, style, parts
        self._options = [] if options is None else options
        self.common = common

    def make(self, part, build, colour, bones, sub=None, smooth=None, option=None):
        """One mesh part: build(bm) then subdivide, shade, colour and skin it. sub/smooth default to the style's.
        option=(group, choice, default[, none]): the part is one choice of an option group (the buck's antlers: ("Antlers", "10-point", True, "None (shed)"));
        it is kept as a mesh of its own, not joined into the animal, and carries them as custom properties for common.describe (option_group, option,
        option_default, option_order: the order the choices were made in, and option_none: the label of showing no choice, when the group may show none)."""
        bm = bmesh.new()
        build(bm)
        obj = common.new_mesh_object(f"{self.name}_{part}", bm, self.coll, "paint_white")
        s = self.style["sub"] if sub is None else sub
        if s:
            common.subsurf(obj, s)
        common.smooth(obj, self.style["smooth"] if smooth is None else smooth)
        common.paint_faces(obj, colour)
        quadruped_rig.weights(obj, self.rig, bones)
        if option is None:
            self._parts.append(obj)
        else:
            obj["option_group"], obj["option"], obj["option_default"] = option[0], option[1], bool(option[2])
            obj["option_order"] = sum(1 for o in self._options if o["option_group"] == option[0])
            if len(option) > 3:
                obj["option_none"] = option[3]
            self._options.append(obj)
        return obj


def _body_at(body, y):
    """Centre height of the body at y, by linear interpolation of its sections (y runs front to back)."""
    for (y0, z0, *_), (y1, z1, *_) in zip(body, body[1:]):
        if y0 <= y <= y1:
            t = (y - y0) / (y1 - y0) if y1 != y0 else 0.0
            return z0 + (z1 - z0) * t
    return body[0][1] if y < body[0][0] else body[-1][1]


def skeleton(sp):
    """Bone positions (left side, mirrored by quadruped_rig.build) derived from the species numbers."""
    body, head, tail = sp["body"], sp["head"], sp["tail"]
    y_front, y_rear = body[0][0], body[-1][0]
    length = y_rear - y_front
    ys = [y_rear - 0.20 * length, y_rear - 0.39 * length, y_rear - 0.67 * length, head[0][0]]
    zs = [_body_at(body, y) for y in ys]
    bones = {
        "Root": ((0, 0, 0), (0, y_front * 0.14, 0)),
        "Hips": ((0, ys[0], zs[0]), (0, ys[1], zs[1])),
        "Spine": ((0, ys[1], zs[1]), (0, ys[2], zs[2])),
        "Chest": ((0, ys[2], zs[2]), (0, ys[3] + 0.04, _body_at(body, ys[3]) + 0.06)),
        "Neck1": ((0, head[0][0] + 0.04, head[0][1]), (0, head[1][0], head[1][1])),
        "Neck2": ((0, head[1][0], head[1][1]), (0, head[2][0], head[2][1])),
        "Head": ((0, head[2][0], head[2][1]), (0, head[-1][0], head[-1][1])),
        "Ear_L": ((sp["ear_x"] * 0.6, sp["ear_y"], sp["ear_z"]), (sp["ear_x"] * 1.25, sp["ear_y"], sp["ear_z"] - 0.03)),
    }
    for kind, leg in (("Front", sp["front"]), ("Hind", sp["hind"])):
        p, (knee, ankle), x, y0 = leg["profile"], leg["joints"], leg["x"], leg["y"]
        bones[f"{kind}Upper_L"] = (_leg_point(leg, leg.get("root", 0)), _leg_point(leg, knee))        # root: the ring the leg swings from, when the shoulder blade is drawn above it
        bones[f"{kind}Lower_L"] = (_leg_point(leg, knee), _leg_point(leg, ankle))
        bones[f"{kind}Foot_L"] = (_leg_point(leg, ankle), (x, y0 + p[-1][1], 0.0))
    t = [(0, y, z) for z, y, _ in tail]
    a, b = len(t) // 3, 2 * len(t) // 3
    bones["Tail1"] = (t[0], t[a])
    bones["Tail2"] = (t[a], t[b])
    bones["Tail3"] = (t[b], t[-1])
    return bones


def _leg_dx(ring):
    """A leg ring's sideways offset from the leg's x: a profile ring is (z, dy, hx, hy) or (z, dy, hx, hy, dx) (dx > 0 is outwards, so a top ring with dx < 0 sits inside the body)."""
    return ring[4] if len(ring) > 4 else 0.0


def _leg_point(leg, i):
    """The left leg's ring i as a bone end: (x, y, z)."""
    r = leg["profile"][i]
    return (leg["x"] + _leg_dx(r), leg["y"] + r[1], r[0])


def gait_leg(sp):
    """The leg length the gait clips are fitted to (quadruped_walk.py's LEG_LENGTH): sp["gait_leg"], else the height of the front leg's first ring that is not set
    into the body (a ring with a dx is the shoulder joint inside the chest: measuring from it would make every gait longer and faster than the leg)."""
    if "gait_leg" in sp:
        return sp["gait_leg"]
    return next(r[0] for r in sp["front"]["profile"] if not _leg_dx(r))


def _section(y, z, w, h, keel, n):
    """A body or head cross-section: common.ring_y's superellipse, its lower half narrowed by `keel` towards the bottom (0: the plain ring; 0.4: the bottom 40 %
    narrower than the middle, a rib cage's keel or a jaw)."""
    from mathutils import Vector
    if not keel:
        return common.ring_y(y, 0, z, w, h, n=n)
    return [Vector((w * u * (1.0 - keel * max(0.0, -v)), y, z + h * v)) for u, v in common._superellipse(n, 2.4)]


def _sections(sp, key, n):
    """The rings of sp[key] ("body" or "head"), with sp[key + "_keel"] (one factor per ring) when the species gives one."""
    keel = sp.get(key + "_keel") or [0.0] * len(sp[key])
    if len(keel) != len(sp[key]):
        raise ValueError(f"{sp['name']}: {len(keel)} {key}_keel factors for {len(sp[key])} {key} sections")
    return [_section(y, z, w, h, k, n) for (y, z, w, h), k in zip(sp[key], keel)]


def _ball(bm, centre, radius, n=6):
    """A faceted ball (5 rings round the X axis), for an eyeball: rounder than a box and no corners to stand off the head."""
    from math import cos, pi, sin
    cx, cy, cz = centre
    rings = [common.ring_x(cx + radius * cos(pi * k / 4), cy, cz, max(radius * sin(pi * k / 4), 0.0001), max(radius * sin(pi * k / 4), 0.0001), n=n)
             for k in range(5)]
    common.loft(bm, rings)


# where the eyes sit: behind the nose by `gap` of the head's length from the ears (the head runs neck to nose, the ears are at sp["ear_y"]), `inset` how far
# the eyeball's centre is set into the head, as a fraction of the eyeball's radius, below the head's measured surface (0.55: a bit under half the ball shows), `up` a fraction of its half height above its centre, `forward` how much they look forward rather than
# sideways, `size` the eyeball's radius as a fraction of the head's half height: a prey animal's are on the sides of the head, a predator's face forward
EYES_SIDE = {"gap": 0.14, "inset": 0.55, "up": 0.32, "forward": 0.15, "size": 0.16}
EYES_FRONT = {"gap": 0.20, "inset": 0.55, "up": 0.34, "forward": 0.80, "size": 0.16}


def _head_at(head, y):
    """(centre z, half width, half height) of the head at y, interpolated between its rings (they run neck to nose: y falls)."""
    for a, b in zip(head, head[1:]):
        if a[0] >= y >= b[0]:
            f = (a[0] - y) / (a[0] - b[0]) if a[0] != b[0] else 0.0
            return tuple(a[i] + (b[i] - a[i]) * f for i in (1, 2, 3))
    last = head[-1] if y < head[-1][0] else head[0]
    return last[1], last[2], last[3]


def _surface_x(ctx, y, z, fallback):
    """The x of the head's side surface at (y, z): a ray from the middle of the head, out along +X, against the head part (the head is a polygon that
    curves away from the face, so its width at a given height is not a fraction of its ring's half width)."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    head = next((o for o in ctx._parts if o.name.endswith("_head")), None)
    if head is None:
        return fallback
    me = head.data
    tree = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
    hit = tree.ray_cast(Vector((0.0, y, z)), Vector((1.0, 0.0, 0.0)))
    return hit[0].x if hit[0] is not None else fallback


def _eyes_and_nose(ctx, sp):
    """Every animal gets eyes, and a muzzle with nostrils, unless its species made its own (cats, dogs' noses): a white eyeball set into each side of the
    head in front of the ears with a black pupil on the side it looks towards, and two nostrils at the tip of the nose. The eyeballs are round and their
    centres are inside the skull, so they bulge out of it instead of standing off it (the head is a polygon that curves away from the face).
    sp["eyes"] (EYES_SIDE by default; a species can pass its own dict: the dogs and cats do, and EYES_FRONT is the preset for a forward-looking one) says where."""
    from math import hypot
    head = sp["head"]
    have = {o.name[len(ctx.name) + 1:].split(".")[0] for o in ctx._parts}
    pos = sp.get("eyes", EYES_SIDE)
    length = abs(head[0][0] - head[-1][0])
    y = sp["ear_y"] - pos["gap"] * length                              # in front of the ears
    z, w, h = _head_at(head, y)
    r = pos["size"] * h
    cz = z + pos["up"] * h
    cx = _surface_x(ctx, y, cz, 0.8 * w) - pos["inset"] * r                 # the head's surface at the eye's height, measured, less the inset
    cy = y
    dx, dy = 1.0 - pos["forward"], pos["forward"]                      # the way the eyes look: out to the side and forward
    norm = hypot(dx, dy)
    dx, dy = dx / norm, dy / norm
    if "eyes" not in have and not sp.get("painted_eyes"):
        ctx.make("eyes", lambda bm: [_ball(bm, (s * cx, cy, cz), r) for s in (-1, 1)], lambda c, n: sp.get("eye_colour", "paint_white"), ["Head"], sub=0, smooth=False)
        ctx.make("pupils", lambda bm: [_ball(bm, (s * (cx + dx * 0.62 * r), cy - dy * 0.62 * r, cz), 0.62 * r) for s in (-1, 1)],
                 lambda c, n: sp.get("pupil_colour", "black"), ["Head"], sub=0, smooth=False)
    if "nose" not in have and "nostrils" not in have and not sp.get("painted_nose"):
        tip = head[-1]

        def nostrils(bm):
            for s in (-1, 1):
                common.add_box(bm, (s * 0.40 * tip[2], tip[0] + 0.004, tip[1] + 0.20 * tip[3]), (0.22 * tip[2], 0.02, 0.24 * tip[3]))
        ctx.make("nostrils", nostrils, lambda c, n: "black", ["Head"], sub=0, smooth=False)


def _stripes(c):
    """Leaning bands a face or two wide: down the trunk, round the legs (below 0.24 m)."""
    along = c.z if c.z < 0.24 else c.y + 0.2 * c.z
    return math.sin(2 * math.pi * along / 0.11) > 0.45


def _blotches(c):
    """Irregular patches from noise, which differs from one side to the other."""
    return noise.noise(c * 8.0 + Vector((3.1, 7.7, 1.3))) + 0.3 * noise.noise(c * 19.0) > 0.16


_MARKS = {"stripes": _stripes, "blotches": _blotches}


def _paint_marks(mesh, coat, mark, shape):
    """Paint the faces of the colour `coat` that the shape picks with the colour `mark`: only their UVs change."""
    on, index = common.swatch_index(coat), common.swatch_index(mark)
    spot = ((index % common.GRID + 0.5) / common.GRID, 1.0 - (index // common.GRID + 0.5) / common.GRID)
    uv = mesh.data.uv_layers.active.data
    for poly in mesh.data.polygons:
        if common.swatch_of_uv(*uv[poly.loop_start].uv) == on and _MARKS[shape](poly.center):
            for li in poly.loop_indices:
                uv[li].uv = spot


def _jitter_uvs(mesh, every_face=False):
    """Move each face's UVs a hair (under 0.004 of the palette, inside its swatch) by its index, so that neighbouring faces (their indices differ by less than 25, which they do in a loft) do not share a corner's attributes.
    Unity merges the corners of a model that have the same position, normal and UV, so a model whose coats are the same mesh painted differently ends up with a different
    vertex count in each coat (a flat stretch of two neighbours is one vertex in a coat where they are the same colour and two in another): this keeps every coat's
    vertex order and count the same (species_farm_dog.py; the game swaps one coat's mesh for another's, DogSkin).
    every_face: no two faces alike, for a coat whose markings cut across neighbouring faces (two faces of one colour that are 25 apart would be merged in one coat and not in another)."""
    uv = mesh.data.uv_layers.active.data
    for poly in mesh.data.polygons:
        if every_face:
            du, dv = (poly.index % 64 - 31.5) * 0.0004, (poly.index // 64 % 64 - 31.5) * 0.0004
        else:
            du, dv = ((poly.index % 5) - 2) * 0.0015, (((poly.index // 5) % 5) - 2) * 0.0015
        for li in poly.loop_indices:
            uv[li].uv = (uv[li].uv[0] + du, uv[li].uv[1] + dv)


def _leg_shape(sp, st, kind, s):
    """The function that builds one leg's mesh: the species' own, or a loft of its profile."""
    own = sp.get("shapes", {}).get("leg")
    if own:
        return lambda bm: own(bm, kind, s)
    leg, n = sp[kind], sp.get("leg_n", st["leg_n"])
    return lambda bm: common.loft(bm, [common.ring_z(r[0], s * (leg["x"] + _leg_dx(r)), leg["y"] + r[1], r[2], r[3], n=n) for r in leg["profile"]])


def _record_parts(name, objects):
    """What the parts were, for audit_animals.py: name -> (world vertices, triangles), taken before they are joined into one mesh."""
    LAST_PARTS.clear()
    LAST_OPTIONS.clear()
    for o in objects:
        o.data.calc_loop_triangles()
        key = o.name[len(name) + 1:].split(".")[0]
        LAST_PARTS[key] = ([o.matrix_world @ v.co for v in o.data.vertices], [tuple(t.vertices) for t in o.data.loop_triangles])
        if "option_group" in o:
            LAST_OPTIONS[key] = (o["option_group"], o["option"], bool(o["option_default"]))


def _pin_leg_top(obj, z, trunk):
    """The top of a leg drawn up the flank stays in the trunk: weighted by distance it rocks with the leg and comes out of the skin as a slab."""
    for v in obj.data.vertices:
        if v.co.z > z:
            for g in obj.vertex_groups:
                g.remove([v.index])
            obj.vertex_groups[trunk].add([v.index], 1.0, "REPLACE")


def _pin_paw(obj, below, foot):
    """The paw follows its foot bone alone, so that it stays flat on the floor however the joints above it bend."""
    group = obj.vertex_groups[foot]
    for v in obj.data.vertices:
        if v.co.z < below:
            for g in obj.vertex_groups:
                g.remove([v.index])
            group.add([v.index], 1.0, "REPLACE")


def _make_leg(ctx, sp, st, kind, s):
    """One leg, weighted to its three bones; a leg drawn up the flank (`root`) also follows the trunk bone it lies on."""
    K, side = kind.capitalize(), "R" if s < 0 else "L"
    bones = [f"{K}{p}_{side}" for p in ("Upper", "Lower", "Foot")]
    root, trunk = sp[kind].get("root"), "Chest" if kind == "front" else "Hips"
    weld = sp.get("weld", {}).get(kind)
    if root and not weld:
        bones.append(trunk)
    obj = ctx.make(f"leg_{kind}_{side.lower()}", _leg_shape(sp, st, kind, s), sp.get("leg_coat", sp["coat"]), bones)
    if weld:
        leg_weld.skin(next(o for o in ctx._parts if o.name.endswith("_body")), obj, weld, bones[0])
    elif root:
        _pin_leg_top(obj, sp[kind]["profile"][root][0] + 0.01, trunk)
    if quadruped_rig.paw_limit(sp["name"]):
        _pin_paw(obj, max(0.6 * sp[kind]["profile"][sp[kind]["joints"][1]][0], 0.022 / sp.get("scale", 1.0)), bones[2])


def build(sp, style="smooth", rig_name=None):
    """Build the species in the given style; returns (mesh object, rig object). Exports nothing."""
    st = STYLES[style]
    name = f"GN_{sp['name']}_{style}"
    common.setup_scene()
    coll = common.fresh_collection(name)
    rig = quadruped_rig.build(rig_name or f"{name}_Rig", skeleton(sp), coll)
    rig["paw_limit"] = quadruped_rig.paw_limit(sp["name"])
    rig["stride_share"] = quadruped_rig.stride_share(sp["name"])           # read by quadruped_walk.py
    rig["walk_drop"] = quadruped_rig.walk_drop(sp["name"])
    rig["idle_trunk"] = quadruped_rig.idle_trunk(sp["name"])
    rig["tail_swing"], rig["tail_lift"] = quadruped_rig.tail_carry(sp["name"])          # the same
    rig["gait_leg"] = gait_leg(sp)                                   # read by quadruped_walk.py
    rig["even_walk"] = int(sp.get("even_walk", False))               # the same
    rig["flat_paw"] = int(sp.get("flat_paw", False))                 # the same
    parts, options = [], []
    ctx = Context(name, coll, rig, st, parts, options)

    # a species can ask for its own number of sides, whatever the style (the farm dog's head and tail need theirs to read as a dog's; they do not follow the style's)
    body_n = sp.get("body_n", st["body_n"])
    head_n, tail_n = sp.get("head_n", st["head_n"]), sp.get("tail_n", st["tail_n"])
    shapes = sp.get("shapes", {})                                    # a species may build a part's mesh itself (the pets, pet_shapes.py): {"body": build(bm), "head", "tail", "leg": build(bm, kind, side sign)}
    ctx.make("body", shapes.get("body") or (lambda bm: common.loft(bm, _sections(sp, "body", body_n))),
             sp["coat"], sp.get("body_bones", ["Hips", "Spine", "Chest"]), sub=st["sub_body"])
    ctx.make("head", shapes.get("head") or (lambda bm: common.loft(bm, _sections(sp, "head", head_n))),
             sp.get("head_coat", sp["coat"]), sp.get("head_bones", ["Chest", "Neck1", "Neck2", "Head"]))
    for s in (-1, 1):
        for kind in ("front", "hind"):
            _make_leg(ctx, sp, st, kind, s)
    ctx.make("tail", shapes.get("tail") or (lambda bm: common.loft(bm, [common.ring_z(z, 0, y, r, r, n=tail_n) for z, y, r in sp["tail"]])),
             sp.get("tail_coat", sp["coat"]), ["Tail1", "Tail2", "Tail3"], sub=0)
    if "extras" in sp:
        sp["extras"](ctx)
    _eyes_and_nose(ctx, sp)

    _record_parts(name, parts + options)
    seam = [v.co.copy() for o in parts if sp.get("weld") and "_leg_" in o.name for v in o.data.vertices[:8]]
    mesh = common.join(parts, name)
    if seam:
        leg_weld.close_seams(mesh, seam)
    mesh.location = (0, 0, 0)
    if "marks" in sp:
        _paint_marks(mesh, *sp["marks"])
    if sp.get("uv_jitter"):
        _jitter_uvs(mesh, sp["uv_jitter"] == "every face")
    quadruped_rig.bind(mesh, rig)
    for o in options:                                                               # each option choice skinned on its own, beside the joined animal
        quadruped_rig.bind(o, rig)
    if not math.isclose(sp.get("scale", 1.0), 1.0):                                 # the drawn animal scaled to its real size (the wildlife, the fawn)
        rig.scale = (sp["scale"],) * 3
    return mesh, rig, coll
