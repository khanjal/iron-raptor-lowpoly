"""Sitting presses the seat of a garment flat (the shape key `Seated`). What it brings into view must not be paint that nobody sees standing: the colored
underside of a jacket, pulled down round the hips, was a teal block between its hem and the seat."""

import copy
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glbrig  # noqa: E402
from peoplerig import GREYS, ROOT, TAILED, Skinned, tail_points  # noqa: E402
from test_people_transitions import pressed_points, pressed_share  # noqa: E402

CELL = .006                 # metres between the level lines of sight
ROUND = .30                 # metres round the hips that are looked at
SIDES = {"behind": (0, -1), "left": (1, 0), "right": (-1, 0)}         # (x, z) toward the eye
AROUND = [(math.sin(math.radians(a)), math.cos(math.radians(a))) for a in range(0, 360, 45)]
OTHERS = tuple(f"GP_Reptilian_0{n}" for n in range(1, 8)) + tuple(f"GP_Shadow_0{n}" for n in range(1, 7))
SHOWN = .0010               # square metres of such paint that may come into view on one side
SHOWN_MORE = {"GP_Shadow_06": .0012}  # black on black behind the plume's root
DRAWN = .010                # metres the pressing moves a face that it draws into view; a leg that a lifted skirt uncovers stays where it is
MOMENTS = (("Sit", 0.0), ("SitDown", .55), ("SitDown", .75), ("StandUp", .35))         # clips and how far through them


def cells(low, high):
    """The numbers of the lines of sight between two places, within what is looked at."""
    count = round(ROUND / CELL)
    return range(max(-count, math.ceil(low / CELL)), min(count, math.floor(high / CELL)) + 1)


def met(corners):
    """((across, up) cell, how near the eye) of each line of sight that meets a triangle of (across, up, near)."""
    a, b, c = corners
    det = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
    if abs(det) < 1e-12:
        return
    for column in cells(min(a[0], b[0], c[0]), max(a[0], b[0], c[0])):
        for row in cells(min(a[1], b[1], c[1]), max(a[1], b[1], c[1])):
            x, y = column * CELL - a[0], row * CELL - a[1]
            u, v = (x * (c[1] - a[1]) - (c[0] - a[0]) * y) / det, ((b[0] - a[0]) * y - x * (b[1] - a[1])) / det
            if u >= 0 and v >= 0 and u + v <= 1:
                yield (column, row), a[2] + u * (b[2] - a[2]) + v * (c[2] - a[2])


def seen(points, faces, middle, way):
    """{(across, up) cell: the face nearest the eye there}, looking level at the hips. way: (x, z) toward the eye."""
    nearest = {}
    flat = [((p[0] - middle[0]) * way[1] - (p[2] - middle[2]) * way[0], p[1] - middle[1], p[0] * way[0] + p[2] * way[1]) for p in points]
    for number, face in enumerate(faces):
        for cell, near in met([flat[i] for i in face]):
            if cell not in nearest or near > nearest[cell][0]:
                nearest[cell] = near, number
    return {cell: number for cell, (_near, number) in nearest.items()}


def hips(model, pose):
    return glbrig.apply(pose[model.model.names.index("pelvis")], model.at("pelvis"))


def hidden_standing(model, over=frozenset()):
    """The faces near the hips that no level look from around shows, standing. over: points of parts that hide nothing for this (a tail, which
    moves aside to sit: the hide behind it is the body's own, seen whenever it does)."""
    pose = model.pose("Idle", 0)
    points = model.skinned(pose)
    looked = [number for number, face in enumerate(model.faces) if face[0] not in over]
    faces = [model.faces[number] for number in looked]
    shown = {looked[n] for way in AROUND for n in seen(points, faces, hips(model, pose), way).values()}
    return {number for number in looked if number not in shown}


def uncovered(model, over=frozenset()):
    """{(clip, how far, side): square metres} where pressing the seat draws paint hidden standing out over another color."""
    flat, found = pressed_points(model), {}
    drawn = {n for n in hidden_standing(model, over) if max(math.dist(model.points[i], flat[i]) for i in model.faces[n]) > DRAWN}
    for clip, part in MOMENTS:
        if clip not in model.model.clips:
            continue
        key = round(part * (model.model.keys(clip) - 1))
        on = pressed_share(model.model, model.mesh_number, clip, key)
        pressed = copy.copy(model)
        pressed.points = [tuple(a + (b - a) * on for a, b in zip(p, q)) for p, q in zip(model.points, flat)]
        pose = model.pose(clip, key)
        for side, way in SIDES.items():
            before, after = (seen(who.skinned(pose), model.faces, hips(model, pose), way) for who in (model, pressed))
            changed = [cell for cell, face in after.items() if face in drawn and (cell not in before or model.swatches[before[cell]] != model.swatches[face])]
            found[clip, part, side] = len(changed) * CELL * CELL
    return found


def belt_seen(model, colour):
    """(square metres of a colour seen from in front at the start of Sit without the pressing, the same with it)."""
    pose, pressed = model.pose("Sit", 0), copy.copy(model)
    pressed.points = pressed_points(model)
    return [sum(model.swatches[face] == colour for face in seen(who.skinned(pose), model.faces, hips(model, pose), (0, 1)).values()) * CELL * CELL
            for who in (model, pressed)]


class SeatPaint(unittest.TestCase):
    def test_pressing_the_seat_does_not_cover_the_belt(self):
        model = Skinned(ROOT / "site" / "models" / "GP_Grey_02.glb", 0)
        model.mesh_number = 0
        before, after = belt_seen(model, "leather_brown")
        self.assertGreater(before, .002)
        self.assertGreater(after, .9 * before)

    def test_no_hidden_paint_comes_into_view_sitting(self):
        """The Greys, Reptilians and Shadows so far: GP_FarmerSpouse_01, GP_Nordic_07 and GP_Nordic_09 still have the fault, GP_FbiAgentF_01 and GP_Nordic_04 slightly (NOTES.md)."""
        for pid in (*GREYS, *OTHERS):
            model = Skinned(ROOT / "site" / "models" / f"{pid}.glb", 0)
            model.mesh_number = 0
            over = tail_points(model) if pid in TAILED else frozenset()
            for (clip, part, side), area in uncovered(model, over).items():
                with self.subTest(pid, clip=clip, part=part, side=side):
                    self.assertLessEqual(area, SHOWN_MORE.get(pid, SHOWN))


if __name__ == "__main__":
    unittest.main()
