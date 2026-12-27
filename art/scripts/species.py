"""Species descriptions for quadruped_builder.py. All animals face -Y, Z up, feet on z = 0.

Each entry gives, in metres:
    body    sections front to back:  (y, centre z, half width, half height)
    head    neck and head sections, neck root first, nose last:  (y, centre z, half width, half height)
    front / hind   x, y of the leg, joints = (knee-or-hock ring, ankle ring), profile rings top to ground:
                   (z, y offset, half x, half y). Front legs have 5 rings, hind legs 6.
    tail    (z, y, radius) top to tip
    ear_x, ear_y, ear_z   where the ear bone sits (left side)
    coat(c, n) / head_coat / tail_coat / leg_coat   -> palette swatch for a face centred at c with normal n (leg_coat optional, defaults to coat)
    extras(ctx) optional hook that adds parts with ctx.make(name, build(bm), colour, bones)
"""

import common
import farm_heads
import pet_shapes as ps

B, W, K = "black", "paint_white", "pink"


def _box(bm, *a, **k):
    common.add_box(bm, *a, **k)


def tube(bm, points, radii, n=6):
    """A round tube along a path (horns, tusks, a curved tail): a ring of n points perpendicular to the path at every point, radii[i] wide at
    points[i]; the ends are closed. Lofted rings in a plane (ring_z) would go flat where a horn turns to the horizontal."""
    from math import cos, pi, sin
    from mathutils import Vector
    pts = [Vector(p) for p in points]
    rings = []
    u = None
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        if u is None:
            up = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((0, 1, 0))
            u = t.cross(up).normalized()
        else:
            u = (u - t * t.dot(u)).normalized()                  # carry the frame along the path (parallel transport): a ring never turns about the path
        v = t.cross(u).normalized()
        rings.append([p + radii[i] * (cos(2 * pi * k / n) * u + sin(2 * pi * k / n) * v) for k in range(n)])
    common.loft(bm, rings)


# ===== Cow (Holstein), 1.45 m at the withers: drawn in cm on pet_shapes' planes ===============================
def _udder_bone(rig):
    """A bone of its own for the udder, under the hips: lying down, the udder is pushed up into the belly instead of sinking through the floor
    (clips_farm_rest.py). It rests where the hips would carry it, so every other clip looks the same."""
    import bpy
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    bone = rig.data.edit_bones.new("Udder")
    bone.head, bone.tail = (0.0, 0.62, 0.82), (0.0, 0.62, 0.45)
    bone.parent = rig.data.edit_bones["Hips"]
    bone.use_connect = False
    bpy.ops.object.mode_set(mode="OBJECT")


def _cow_udder(ctx, _p, _tree):
    c = ctx.common
    _udder_bone(ctx.rig)
    # the top ring is inside the belly, so the udder grows out of the body and does not hang under it
    ctx.make("udder", lambda bm: c.loft(bm, [c.ring_z(0.82, 0, 0.62, 0.12, 0.15, n=8), c.ring_z(0.64, 0, 0.62, 0.145, 0.18, n=8),
                                              c.ring_z(0.52, 0, 0.62, 0.12, 0.14, n=8), c.ring_z(0.45, 0, 0.62, 0.07, 0.08, n=8)]), lambda c_, n: K, ["Udder"], sub=0, smooth=False)

    def teats(bm):
        for dx in (-0.06, 0.06):
            for dy in (0.55, 0.69):
                c.loft(bm, [c.ring_z(0.49, dx, dy, 0.02, 0.02, n=6), c.ring_z(0.39, dx, dy, 0.016, 0.016, n=6)])
    ctx.make("teats", teats, lambda c_, n: K, ["Udder"], sub=0, smooth=False)


def _cow():
    def b(y, top, bottom, w):
        return ps.ring(y, top, bottom, w, tw=0.42, bw=0.46, up=0.72, lo=0.32)

    head = farm_heads.cow()
    d = {
        # a deep barrel, level along the back, the hip bones wide and square above the thighs
        "body": [b(-88, 131, 76, 18), b(-66, 143, 66, 29), b(-34, 145, 63, 33), b(2, 141, 61, 35), b(36, 141, 66, 34), b(66, 144, 74, 32), b(86, 138, 86, 24), b(93, 126, 98, 11)],
        # trunk and neck in one skin: a level back, a deep belly, the brisket low between the legs, hip bones wide and square
        "hide": [((-109, 136), (-111, 106), 12, 0.50, 0.68, 0.32), ((-98, 137), (-102, 98), 13, 0.40, 0.66, 0.34), ((-84, 139), (-92, 86), 16.5, 0.32, 0.64, 0.34), ((-70, 143), (-80, 73), 22, 0.26, 0.62, 0.32),
                 ((-52, 146), (-58, 63), 28, 0.24, 0.62, 0.32), ((-34, 144), (-34, 61), 32, 0.30, 0.62, 0.34), ((-4, 141), (-2, 58.5), 36, 0.36, 0.60, 0.36), ((28, 141.5), (36, 62), 36, 0.42, 0.64, 0.36),
                 ((52, 146), (56, 70), 32.5, 0.62, 0.80, 0.32), ((74, 143.5), (82, 85), 25, 0.50, 0.76, 0.30), ((88, 139), (88, 98), 15, 0.44, 0.70, 0.32), ((93, 126), (91, 106), 7, 0.50, 0.66, 0.34)],
        "muscles": ((32, 100, 10, 24, -2.5), (-28, 92, 10, 22, -1.5)),
        "neck": [(-64, 110, 25, 33, 14), (-90, 116, 18.5, 26, 18), (-109, 121, 13.5, 18, 22)],
        "net": head["net"], "head": head["net"].rings(), "ears": head["ears"], "eyes": head["eyes"],
        "front": {"x": 20, "y": -50, "joints": (5, 7), "root": 1, "profile": [(128, 6, 4, 10, -5), (108, -2, 8, 18, 4.5), (88, -4, 11, 17, 3), (74, -1, 11, 14, 0.5), (60, 0, 8.6, 11.0), (46, -0.6, 7.6, 9.0),
                                                                           (29, 0, 5.6, 6.6), (14, 0, 6.2, 7.3), (10, -0.6, 6.9, 8.1), (0, -1.6, 8.0, 9.8)]},
        "hind": {"x": 19, "y": 58, "joints": (5, 7), "root": 1, "profile": [(123, 1, 5, 12.6, -6.8), (110, 4, 9, 22, 7), (94, 3, 12, 23.2, 7), (76, -4, 11.5, 16.5, 1.2), (61, 3, 8.4, 12.0), (48, 8, 6.6, 9.4),
                                                                         (30, 6, 5.4, 6.8), (14, 2.4, 6.0, 7.1), (10, 1.4, 6.7, 7.9), (0, 0, 7.8, 9.8)]},
        "weld": {"front": {"at": 3, "start": 5, "rings": [(70, -3, 9.5, 17, 3, 12, -2), (56, 0, 8.4, 10.6, 0.5, 2, 0)], "pull": (0.1, 0.15, 0.35, 0.45, 0.45, 0.4, 0.3, 0.1), "blend": (0.85, 1.0), "swell": 1.5},
                 "hind": {"at": 7, "start": 5, "rings": [(76, 3, 10, 22, 3.8, 10, 14), (58, 4, 8.8, 12, 0, 2, 5)], "pull": (0.2, 0.45, 0.5, 0.5, 0.5, 0.55, 0.4, 0.15), "blend": (0.85, 1.0), "swell": 1.5}},
        "tail": [(85, 131, 3.4), (95, 122, 3.6), (99, 100, 2.8), (100, 74, 2.5), (100, 60, 4.6), (100, 42, 5.4), (99, 27, 1.2)],
        "feet": "cloven", "gait_leg": 86.0, "more": [_cow_udder, *head["more"]],
    }
    # eight letters: the patches differ left and right (pet_shapes); A white, B black, P pink
    coat = {
        # the Holstein's blotches, a row for each stretch of the skin: a black neck and shoulder, a white girth, a patch that starts sooner on the left, a black rump
        "hide": ["BBBBBBBB", "BBBBBBBB", "BBBBBBBB", "BBBAABBB", "BBBAABBB", "BAAAAAAB", "AAAAAAAA", "BAAAAAAA", "BBAAABBB", "BBAAABBB", "AAAAAAAA"],
        "head": head["coat"], "head_caps": head["caps"],
        "front": ["BBAAAABB"] * 2 + ["A"] * 5 + ["F"], "hind": ["BBAAAAAA"] * 2 + ["A"] * 5 + ["F"], "tail": ["A", "A", "A", "B", "B", "B"],
    }
    return ps.pet("Cow", {"A": W, "B": B, "P": K, "E": "fabric_pink", "F": "dark_brown", "R": "bark", "K": "rubber", "H": "enamel_white"}, d, coat)


COW = _cow()


import species_farm
SPECIES = {"cow": COW, **species_farm.FARM}

import species_pets
SPECIES.update(species_pets.DOGS)
SPECIES.update(species_pets.DOG_SKINS)
SPECIES.update(species_pets.CATS)
import species_wild
SPECIES.update(species_wild.WILD)
import species_small
SPECIES.update(species_small.SMALL)
