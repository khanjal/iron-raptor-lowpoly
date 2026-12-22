"""What a viewer would see wrong on a dressed person, measured by casting rays at it from all round, in every clip and in three arm poses:

    python art/scripts/kit_view_check.py [recipe,...]

holes  rays whose first face is seen from behind (the export is one-sided, so that face is missing on screen)
open   the same, for a ray that went in through the mouth of a garment named in OPEN_ENDED (up a sleeve, under a skirt): not a fault
poke   rays that meet a piece within 25 mm behind a piece of a lower layer: cloth or skin showing through what covers it"""

import math
import os
import sys

import bpy
from mathutils import Quaternion, Vector
from mathutils.bvhtree import BVHTree

import common
import gp_clips
import kit_check
import kit_hands
import kit_pieces
import kit_people

# name -> (axis, degrees) that turns the left upper arm from the T pose; the right one turns the other way
ARM_POSES = {"down": ((0, 1, 0), 80), "up": ((0, 1, 0), -70), "forward": ((0, 0, 1), -82)}
VIEWS = [(math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)) for e, n in ((0.0, 8), (.35, 4)) for a in (k * 2 * math.pi / n for k in range(n))]
STEP = .011                     # between rays, metres of the unscaled figure
NEAR = .025
# the pieces that are open somewhere by their nature, and where
OPEN_ENDED = {
    **dict.fromkeys(("work_shirt", "tee", "polo", "sweater", "turtleneck", "hoodie", "tank_top", "dress_top"), "sleeves or arm holes, hem and neck"),
    **dict.fromkeys(("trousers", "cargo_trousers", "shorts", "leggings"), "waist and leg ends"),
    **dict.fromkeys(("long_skirt", "short_skirt"), "waist and hem"),
    **dict.fromkeys(("cardigan", "jacket", "suit_jacket", "vest"), "front, cuffs or arm holes and hem"),
    **dict.fromkeys(("campaign_hat", "police_hat", "fedora", "brim_hat", "straw_hat", "cowboy_hat", "bucket_hat", "cap", "hard_hat", "helmet",
                     "beanie", "headscarf"), "under the brim or edge"),
    **dict.fromkeys(("boots", "cowboy_boots", "wellingtons", "dress_shoes", "flats", "trainers", "sandals"), "tops"),
    "apron": "neck band", "full_beard": "under the chin", **dict.fromkeys(("shag", "bob", "long_hair"), "under the ends, behind the neck"),
}


def rim_links(faces):
    """{vertex: its neighbours} along the edges used by one face only."""
    ahead = {}
    for face in faces:
        for a, b in zip(face, face[1:] + face[:1]):
            if ahead.get((b, a)):
                ahead[(b, a)] -= 1
            else:
                ahead[(a, b)] = ahead.get((a, b), 0) + 1
    links = {}
    for (a, b), count in ahead.items():
        if count:
            links.setdefault(a, set()).add(b)
            links.setdefault(b, set()).add(a)
    return links


def chain(links):
    """One run of neighbouring rim vertices, its edges taken out of links."""
    rim = [next(a for a, others in links.items() if others)]
    while links[rim[-1]]:
        here = rim[-1]
        there = links[here].pop()
        links[there].discard(here)
        rim.append(there)
    return rim


def mouths(faces, names):
    """The open ends of the pieces in OPEN_ENDED: (piece, the vertices of one rim in order)."""
    out = []
    for piece in sorted(set(names) & set(OPEN_ENDED)):
        links = rim_links([f for f, name in zip(faces, names) if name == piece])
        while any(links.values()):
            out.append((piece, chain(links)))
    return out


def capped(rims, points):
    """A tree of fans closing every mouth, for asking whether a ray went in through one."""
    verts, fans = list(points), []
    for _piece, rim in rims:
        verts.append(sum((points[i] for i in rim), Vector()) / len(rim))
        fans += [(a, b, len(verts) - 1) for a, b in zip(rim, rim[1:] + rim[:1])]
    return BVHTree.FromPolygons(verts, fans) if fans else None


MOMENTS = 8                 # how many moments of each clip are looked at


def poses():
    """(name, fn(rig)) of every pose looked at."""
    def arms(axis, degrees):
        def pose(rig):
            for side, sgn in (("l", 1), ("r", -1)):
                kit_hands.turn(rig.pose.bones[f"upperarm_{side}"], Quaternion(axis, math.radians(sgn * degrees)))
        return pose

    def clip(run, at):
        return lambda rig: run(rig, at)

    yield "rest", lambda _rig: None
    for name, (axis, degrees) in ARM_POSES.items():
        yield name, arms(axis, degrees)
    for name, (run, _frames) in kit_check.CHECKED.items():
        for at in range(MOMENTS):
            yield f"{name} {at}/{MOMENTS}", clip(run, at / MOMENTS)


def rays(points, way):
    """A square grid of ray starts covering the points, looking against `way`."""
    out = Vector(way).normalized()
    side = out.orthogonal().normalized()
    up = out.cross(side)
    us, vs = [p.dot(side) for p in points], [p.dot(up) for p in points]
    u = min(us) + STEP * .37
    while u < max(us):
        v = min(vs) + STEP * .61
        while v < max(vs):
            yield side * u + up * v + out * 5.0, -out
            v += STEP
        u += STEP


def look(tree, caps, layer, names, points, counts):
    """Add the holes and the show-through of one posed figure to counts."""
    for way in VIEWS:
        for start, ahead in rays(points, way):
            at, _n, face, _d = tree.ray_cast(start, ahead)
            if at is None:
                continue
            counts["rays"] += 1
            judge(tree, caps, (start, ahead, at, face), (layer, names), counts)


def judge(tree, caps, hit, worn, counts):
    """Whether what one ray hit is a hole, seen from behind, or has a lower layer through it."""
    (start, ahead, at, face), (layer, names), normals = hit, worn, counts["normals"]
    if normals[face].dot(ahead) > .08:
        if caps and caps.ray_cast(start, ahead, (at - start).length)[0] is not None:
            counts["open"] += 1
            return
        counts["holes"] += 1
        counts["where"].add(f"hole {names[face]} z={at.z:.2f} x={at.x:.2f} y={at.y:.2f}")
        return
    behind, _n2, under, _d2 = tree.ray_cast(at + ahead * 1e-5, ahead, NEAR)
    if behind is not None and layer[face] < layer[under] <= kit_pieces.LAYERS["outer"] and normals[under].dot(ahead) < 0:
        counts["poke"] += 1
        counts["where"].add(f"poke {names[face]} over {names[under]} z={at.z:.2f} x={at.x:.2f} y={at.y:.2f}")


def check(key):
    recipe = kit_people.all_recipes()[key]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    common.configure(reset=True, out=str(kit_people.ROOT / "out"))
    mesh, rig, _scale = kit_people.make(recipe, "view", common.fresh_collection("view"))
    rig.scale = (1, 1, 1)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="POSE")
    gp_clips.reset(rig)
    gp_clips.REST_LOW = gp_clips.lowest_foot(rig)
    order = [0, *[worn.layer for worn in recipe["pieces"]]]
    titles = ["skin", *[worn.name for worn in recipe["pieces"]]]
    of_vert = mesh["layers"]
    mesh.data.calc_loop_triangles()
    faces = [list(t.vertices) for t in mesh.data.loop_triangles]      # triangles as exported: a bent face has two sides to it
    layer = [order[of_vert[f[0]]] for f in faces]
    names = [titles[of_vert[f[0]]] for f in faces]
    totals = []
    rims = mouths(faces, names)
    for name, pose in poses():
        gp_clips.reset(rig)
        pose(rig)
        bpy.context.view_layer.update()
        posed = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get())
        data = posed.to_mesh()
        points = [posed.matrix_world @ v.co for v in data.vertices]
        normals = [(points[b] - points[a]).cross(points[c] - points[a]).normalized() for a, b, c in faces]
        posed.to_mesh_clear()
        counts = {"rays": 0, "holes": 0, "open": 0, "poke": 0, "normals": normals, "where": set()}
        look(BVHTree.FromPolygons(points, faces), capped(rims, points), layer, names, points, counts)
        totals.append((name, counts))
    print(f"VIEW {key}: " + "; ".join(f"{n} holes {c['holes']} open {c['open']} poke {c['poke']}" for n, c in totals))
    if "--where" in sys.argv:
        for name, c in totals:
            for line in sorted(c["where"])[:int(os.environ.get("ROWS", "8"))]:
                print(f"  {name}: {line}")


if __name__ == "__main__":
    wanted = [a for a in sys.argv[1:] if not a.startswith("--")]
    for who in (wanted[0].split(",") if wanted else kit_people.all_recipes()):
        check(who)
