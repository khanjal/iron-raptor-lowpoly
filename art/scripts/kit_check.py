"""Where does the skin, or a lower layer, come through a piece of the people kit? Poses each recipe in Walk, Run and Sit, at every build, and reports
the worst depth in millimetres of each clip.

    python art/scripts/kit_check.py [farmer,farmer_spouse]     the recipes
    python art/scripts/kit_check.py piece jacket [glasses]     each piece on every base and build, over a plain outfit

A vertex is watched when, at rest, a ray from it away from its bone meets a piece that lies over its own layer. It is through that piece when, posed, the
ray outwards misses and the ray back towards the bone meets it: the depth is the length of that second ray."""

import sys
import time
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_point_line

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import gp_clips
import kit_people
import kit_pieces

BUILDS = {"light": .8, "average": 1.0, "heavy": 1.45}
CHILD_BUILDS = {"light": .55, "average": .70, "heavy": .95}
BASES = ("man", "woman", "elder", "kid")
PLAIN = ("short_hair", "tee", "trousers", "boots")          # what a piece is tried over
CHECKED = {"Idle": (gp_clips.CLIPS["Idle"][0], 4), "Walk": (gp_clips.walking, 12), "Run": (gp_clips.running, 8), "Sit": (gp_clips.seated, 4)}
REACH = .08
AROUND = .30


def inside(tree, point):
    """Walled in on four sides: within the tube of a garment although its own bone says otherwise (an armpit, a shoulder)."""
    return all(tree.ray_cast(point, Vector(way), AROUND)[0] is not None for way in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0)))


def outward(rig, bone, point):
    """The nearest point of the bone to the vertex, and the direction from it to the vertex."""
    pose = rig.pose.bones[bone]
    head, tail = pose.head, pose.tail
    at, along = intersect_point_line(point, head, tail)
    if along < 0.0 or along > 1.0:
        at = head if along < 0.0 else tail
    way = point - at
    return way.normalized(), way.length


def positions(mesh):
    """The posed vertices, then the middle of every face (a face can poke through between its corners)."""
    graph = bpy.context.evaluated_depsgraph_get()
    posed = mesh.evaluated_get(graph)
    data = posed.to_mesh()
    points = [v.co.copy() for v in data.vertices]
    points += [sum((points[i] for i in face.vertices), Vector()) / len(face.vertices) for face in data.polygons]
    posed.to_mesh_clear()
    return points


class Outfit:
    """The mesh of one character, sorted into layers, with each vertex's main bone."""

    def __init__(self, recipe, mesh, rig):
        self.mesh, self.rig = mesh, rig
        layer_of = list(mesh["layers"])
        order = [0, *[piece.layer for piece in recipe["pieces"]]]
        names = [group.name for group in mesh.vertex_groups]
        self.bones = [names[max(v.groups, key=lambda g: g.weight).group] for v in mesh.data.vertices]
        for face in mesh.data.polygons:
            layer_of.append(layer_of[face.vertices[0]])
            self.bones.append(self.bones[face.vertices[0]])
        self.over = {}                     # piece number -> (its faces, the vertices lying under its layer)
        for number, piece in enumerate(recipe["pieces"], 1):
            faces = [list(f.vertices) for f in mesh.data.polygons if layer_of[f.vertices[0]] == number]
            under = [i for i, at in enumerate(layer_of) if order[at] < piece.layer and at != number]
            if faces and piece.covers:
                self.over[number] = (faces, under)

    def watched(self):
        """For each piece, the vertices it covers at rest."""
        points = positions(self.mesh)
        out = {}
        for number, (faces, under) in self.over.items():
            tree = BVHTree.FromPolygons(points, faces)
            covered = []
            for i in under:
                way, _ = outward(self.rig, self.bones[i], points[i])
                if tree.ray_cast(points[i], way, REACH)[0] is not None:
                    covered.append(i)
            out[number] = covered
        return out

    def worst(self, watched):
        """(depth, piece number, bone) of the deepest vertex through a piece in the current pose."""
        points = positions(self.mesh)
        best = (0.0, 0, "")
        for number, covered in watched.items():
            tree = BVHTree.FromPolygons(points, self.over[number][0])
            for i in covered:
                way, length = outward(self.rig, self.bones[i], points[i])
                if tree.ray_cast(points[i], way, REACH)[0] is not None or inside(tree, points[i]):
                    continue
                hit = tree.ray_cast(points[i] - way * 1e-4, -way, min(length, REACH))
                if hit[0] is not None and hit[3] > best[0]:
                    best = (hit[3], number, self.bones[i])
        return best


def check(label, recipe, mf):
    """Print the worst depth of each clip for one character; returns it over all clips, in millimetres."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    common.configure(reset=True, out=str(kit_people.ROOT / "out"))
    coll = common.fresh_collection("check")
    mesh, rig, scale = kit_people.make(recipe, "check", coll, mf=mf)
    rig.scale = (1, 1, 1)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="POSE")
    gp_clips.reset(rig)
    gp_clips.REST_LOW = gp_clips.lowest_foot(rig)
    outfit = Outfit(recipe, mesh, rig)
    watched = outfit.watched()
    line, deepest = [], 0.0
    for clip, (pose, frames) in CHECKED.items():
        worst = (0.0, 0, "")
        for frame in range(frames):
            gp_clips.reset(rig)
            pose(rig, frame / frames)
            worst = max(worst, outfit.worst(watched))
        depth = worst[0] * scale * 1000
        deepest = max(deepest, depth)
        where = f" ({recipe['pieces'][worst[1] - 1].name}, {worst[2]})" if depth >= .5 else ""
        line.append(f"{clip} {depth:.0f} mm{where}")
    print(f"CLIP {label}: " + "; ".join(line))
    return deepest


def builds_of(base):
    return CHILD_BUILDS if base == "kid" else BUILDS


def trial(name, base):
    """A plain outfit on a base, with the piece in place of whatever it clashes with."""
    tried = kit_people.WEAR[name]()
    under = [kit_people.WEAR[other]() for other in PLAIN]
    kept = [worn for worn in under if not set(worn.fills) & set(tried.fills)]
    return {"height": 1.75, "role": "Kid" if base == "kid" else "Farmer", "base": base,
            "look": {"skin": "skin", "brow": "dark_brown", "mouth": "cloth_red"}, "pieces": [*kept, tried]}


def check_piece(name):
    start, worst = time.time(), 0.0
    for base in BASES:
        for size, factor in builds_of(base).items():
            worst = max(worst, check(f"{name} {base} {size}", trial(name, base), factor))
    group = kit_pieces.WARDROBE[name][0]
    print(f"PIECE {name} ({group}): worst {worst:.0f} mm, {time.time() - start:.0f} s")


def check_recipe(who):
    recipe = kit_people.all_recipes()[who]
    for size, factor in builds_of(recipe["base"]).items():
        check(f"{who} {size}", recipe, factor)


if __name__ == "__main__":
    if sys.argv[1:2] == ["piece"]:
        for wanted in sys.argv[2:]:
            check_piece(wanted)
    else:
        for wanted in (sys.argv[1].split(",") if len(sys.argv) > 1 else kit_people.all_recipes()):
            check_recipe(wanted)
