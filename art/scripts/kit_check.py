"""Where does the skin, or a lower layer, come through a piece of the people kit? Poses each recipe in Walk, Run and Sit, at every build, and reports
the worst depth in millimetres of each clip.

    python art/scripts/kit_check.py [farmer,farmer_spouse,crossed]

A vertex is watched when, at rest, a ray from it away from its bone meets a piece that lies over its own layer. It is through that piece when, posed, the
ray outwards misses and the ray back towards the bone meets it: the depth is the length of that second ray."""

import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_point_line

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import gp_clips
import kit_people

BUILDS = {"light": .8, "average": 1.0, "heavy": 1.45}
CHECKED = {"Walk": (gp_clips.walking, 12), "Run": (gp_clips.running, 8), "Sit": (gp_clips.seated, 4)}
REACH = .08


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
                if tree.ray_cast(points[i], way, REACH)[0] is not None:
                    continue
                hit = tree.ray_cast(points[i] - way * 1e-4, -way, min(length, REACH))
                if hit[0] is not None and hit[3] > best[0]:
                    best = (hit[3], number, self.bones[i])
        return best


def check(key, build, mf):
    recipe = kit_people.RECIPES[key]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    common.configure(reset=True, out=str(kit_people.ROOT / "out"))
    coll = common.fresh_collection(key)
    mesh, rig, scale = kit_people.make(recipe, key, coll, mf=mf)
    rig.scale = (1, 1, 1)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="POSE")
    gp_clips.reset(rig)
    gp_clips.REST_LOW = gp_clips.lowest_foot(rig)
    outfit = Outfit(recipe, mesh, rig)
    watched = outfit.watched()
    line = []
    for clip, (pose, frames) in CHECKED.items():
        worst = (0.0, 0, "")
        for frame in range(frames):
            gp_clips.reset(rig)
            pose(rig, frame / frames)
            worst = max(worst, outfit.worst(watched))
        name = recipe["pieces"][worst[1] - 1].name if worst[1] else ""
        line.append(f"{clip} {worst[0] * scale * 1000:.0f} mm" + (f" ({name}, {worst[2]})" if worst[0] else ""))
    print(f"CLIP {key} {build}: " + "; ".join(line))


if __name__ == "__main__":
    for who in (sys.argv[1].split(",") if len(sys.argv) > 1 else kit_people.RECIPES):
        for size, factor in BUILDS.items():
            check(who, size, factor)
