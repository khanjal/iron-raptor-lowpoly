"""The people's sleep clips: LieDown (once, from Sit on a bed's side), Sleep (loop) and GetUp (once, back to Sit). gp_clips.py has them apart from
its CLIPS, for the people named in tools/catalog.py ("sleepers"): another race's body may not be one they can be solved for.

The chain is SitDown, Sit, LieDown, Sleep, GetUp, Sit, StandUp. The root stays where Sit has it: the person sits on the bed's side facing away from it,
swings the legs up to their right and lies down on the back with the head toward their left (the root's +x in the GLB). One convention, not mirrored:
the bed's headboard is on the sitter's left. art/data/lie_moves.json says where the head, the heels and the bed's edge are for each person.

The lying surface in the clips is as high as Sit's seat (gp_seat.SEAT_TOP): for a mattress of another height a game moves the root up by the difference.
The head lies on a pillow lie_sleep.PILLOW higher than that. Coats keep the shape of pressed cloth ("Seated") all through; a skirt goes from it to a
shape of its own, "Lying" (lie_skirt.py).

This file is the way between Blender and the solving, which is done on plain numbers (lie_body.py): lie_sleep.py finds how this body lies, lie_moves.py how
it gets there and back. Both are measured from the rig's own meshes, so another body needs no numbers of its own."""

import json
import math
import os
import time

import bpy
import numpy as np
from mathutils import Matrix, Vector

import clip_kit
import common
import gp_seat
import lie_body
import lie_cloth
import lie_elbow
import lie_fit
import lie_hand
import lie_moves
import lie_sleep
import people_tuck
from lie_body import DRAWN, LYING

FPS = lie_moves.FPS
BREATHS = 2                     # in one loop of Sleep
LOOP = 7.0                      # seconds
SECONDS = {"LieDown": lie_moves.SECONDS, "GetUp": lie_moves.SECONDS}      # the moves, played once
NAMES = ("LieDown", "Sleep", "GetUp")
DATA = common.REPO / "art" / "data" / "lie_moves.json"
RECIPES = common.REPO / "art" / "data" / "lie_recipes.json"     # per model id and move: the trial and the planted hand that the search found
SEARCH = "LIE_SEARCH"           # set in the environment (build_site_assets.py --search-lie), the recipes are searched for anew
LAYERED = ("GP_Nordic_08", "GP_Nordic_09")          # whose cape and hair, or coat, take the closer fit of lie_fit.py
ARM_KEPT_OUT = ("GP_Nordic_03", "GP_Nordic_06")     # with nothing that hangs to be fitted, but an upper arm (06: and its armour) that goes into the ribs
SOLVED = {}                     # {rig name: Solved}: worked out once a rig, asked for at every key


class Solved:
    """One rig's sleep: the person as numbers, the state asleep and the two moves (each made when it is first asked for). A skirt's lying shape goes into
    the meshes' shape key."""

    def __init__(self, rig, gp):
        self.mark = rig.as_pointer()
        self.who = rig.name.split("_Rig")[0]
        self.person = person(rig, gp)
        self.person.body.keeps_out = self.who in ARM_KEPT_OUT
        self.lie = lie_sleep.sleeping(self.person)
        self.moves = {}
        body = self.person.body
        if body.settled is not None:
            shape_skirts(rig, body.settled, LYING)
        # the Nordics only (they have loose points): the moves are found with the cloth as it lies while the knees are up, too
        if body.loose.any() and (body.skirt or (body.cloth & body.loose).any()):
            body.drawn = self.knees_up()
        self.beds = {}
        if body.loose.any() and lie_fit.needed(body):
            self.fit(rig)
        # last, so that what was fitted to the move (the cloth, the hair, the left arm) stays as it is
        self.moves["GetUp"], higher = lie_hand.over_thigh(body, self.move("GetUp"))
        if higher:
            print(f"{self.who} GetUp: the right hand is carried {higher * 1000:.0f} mm higher over the thigh", flush=True)

    def fit(self, rig):
        """Fit the hanging cloth and the long hair to the whole of the three clips (lie_fit.py): what "Lying" is put right by, and the shapes of the moves."""
        body = self.person.body
        poses = {**{name: self.move(name) for name in SECONDS}, "Sleep": [self.asleep(breath) for breath in (0.0, .5, 1.0)]}
        began = time.time()
        fit = lie_fit.Fit(body, {name: poses[name] for name in NAMES}, (lie_sleep.SURFACE, lie_sleep.PILLOW, self.person.edge, self.person.pillow), self.who in LAYERED)
        fit.solve()
        print(f"{self.who}: cloth and hair fitted in {time.time() - began:.0f} s", flush=True)
        for name in SECONDS if fit.cape.any() else ():
            self.moves[name], given = lie_elbow.give_way(body, poses[name], lambda k, pose, name=name: fit.shown(name, k, pose), fit.arms["l"], fit.capes(), (lie_sleep.SURFACE, self.person.edge))
            print(f"{self.who} {name}: the hand gives way by up to {np.linalg.norm(given, axis=1).max() * 1000:.0f} mm", flush=True)
        away = np.zeros((len(fit.shapes), len(body.points), 3))
        away[:, fit.free] = fit.d
        body.settled = body.settled + away[0]
        shape_skirts(rig, body.settled, LYING)
        self.beds = {shape: own for shape, own in zip(fit.shapes[1:], away[1:]) if np.abs(own).max() > 1e-5}
        for shape, own in self.beds.items():
            for obj in clip_kit._meshes(rig):
                if "lie_hair" in obj:
                    obj.shape_key_add(name=shape, from_mix=False).value = 0.0
            shape_skirts(rig, own, shape, "Basis")

    def knees_up(self):
        """How far each point goes, at rest, to lie with the knees drawn up: a skirt's rings round the raised legs, loose cloth draped on them."""
        body = self.person.body
        knees = self.person.with_legs(dict(lie_moves.drawn_up(self.person, self.lie), cloth=0.0))[2]
        if body.skirt:
            return lie_cloth.over_knees(body, knees)
        if (body.loose & ~body.hair).any():          # a cape gives way to the arm that leans behind: held close along the back while one moves
            return lie_cloth.close_to_back(body)
        drawn, draped = lie_cloth.shape(body, knees, lie_sleep.SURFACE, lie_sleep.PILLOW, self.person.edge)
        return np.where(draped[:, None], drawn, body.settled)         # what is behind the body lies as it does asleep

    def asleep(self, breath=0.0):
        return lie_sleep.breathing(self.person, self.lie, breath)

    def move(self, name):
        if name not in self.moves:
            kept = _recipes().get(self.who, {}).get(name)
            if os.environ.get(SEARCH):
                kept = None
            elif not kept:
                print(f"{self.who} {name}: no recorded recipe, searching for one (slow)", flush=True)
            began = time.time()
            self.moves[name], found = lie_moves.move(self.person, name, self.lie, self.asleep(), kept)
            if self.person.body.keeps_out or self.person.body.loose.any() and lie_fit.needed(self.person.body):
                self.moves[name], swung = lie_elbow.clear(self.person.body, self.moves[name], lie_sleep.SURFACE, self.person.edge, self.moves[name][0 if name == "LieDown" else -1])
                print(f"{self.who} {name}: the elbow is swung by {swung.min():.0f} to {swung.max():.0f} degrees", flush=True)
            print(f"{self.who} {name}: {'made from its recipe' if kept else 'searched'} in {time.time() - began:.0f} s", flush=True)
            if not kept:
                _keep(self.who, name, found)
        return self.moves[name]


def _recipes():
    return json.loads(RECIPES.read_text(encoding="utf-8")) if RECIPES.exists() else {}


def _keep(who, name, recipe):
    """Write a searched recipe into art/data/lie_recipes.json."""
    data = _recipes()
    data.setdefault(who, {})[name] = recipe
    RECIPES.write_text(json.dumps(data, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


def solved(rig, gp):
    if rig.name not in SOLVED or SOLVED[rig.name].mark != rig.as_pointer():
        SOLVED[rig.name] = Solved(rig, gp)
    return SOLVED[rig.name]


def body(rig):
    """The rig's bones and skin, its skirts and coats pressed as they are sitting and lying, in the world's metres."""
    skin = gp_seat.Body(rig, cuts=1)
    skin.press(0.0)
    upright = skin.skin.co[:, :3].copy()
    skin.press(1.0)
    s = rig.scale.x
    bones = rig.data.bones
    names = [b.name for b in bones]
    parents = [names.index(b.parent.name) if b.parent else -1 for b in bones]
    if any(parent >= i for i, parent in enumerate(parents)):
        raise ValueError("a bone comes before its parent")
    found = lie_body.Body(names, parents, [b.head_local * s for b in bones], skin.skin.co[:, :3] * s, skin.skin.index, skin.skin.weight, skin.faces,
                          skin.mesh_faces, () if "hair" in people_tuck.read(rig, s) else people_tuck.BONES, skirts(rig))
    hair, cloth = loose_points(rig)
    if hair or cloth:
        found.mark_loose(hair, cloth, upright * s)
    return found


def loose_points(rig):
    """The numbers of the hair and the hanging cloth that a rig's meshes mark for a lying shape of their own (lie_cloth.py): of all meshes, in turn."""
    hair, cloth, start = [], [], 0
    for obj in clip_kit._meshes(rig):
        if LYING in (obj.data.shape_keys.key_blocks if obj.data.shape_keys else ()) and "lie_hair" in obj:
            hair += [start + i for i in obj["lie_hair"]]
            ringed = {tag[0] for tag in json.loads(obj["skirt"])["tags"]} if "skirt" in obj else set()           # lie_skirt.py lays these
            cloth += [start + i for name in (gp_seat.TRAILS, gp_seat.HEMS) for i in obj.get(name, []) if i not in ringed]
        start += len(obj.data.vertices)
    return hair, cloth


def skirts(rig):
    """The rings of the skirts of a rig's outfits (kit_people.skirt_rings) in the world's metres, as lie_skirt.py takes them; None where there are none."""
    s = rig.scale.x
    rows, tags, start = [], {}, 0
    for obj in clip_kit._meshes(rig):
        kept = json.loads(obj["skirt"]) if "skirt" in obj else {"rows": [], "tags": []}
        for number, row, column, out in kept["tags"]:
            tags[start + number] = (len(rows) + row, column, out * s)
        rows += [{"lift": kept.get("lift", 0.0) * s, "drawn": z, "z": z * s, "wide": wide * s, "leg": [value * s for value in leg]} for z, wide, leg in kept["rows"]]
        start += len(obj.data.vertices)
    return {"rows": rows, "tags": tags} if tags else None


def shape_skirts(rig, settled, shape, start_from=gp_seat.SHAPE):
    """Write how far each point of a skirt goes from the pressed shape (or another) to a shape into that one's shape key."""
    start, s = 0, rig.scale.x
    for obj in clip_kit._meshes(rig):
        own = settled[start:start + len(obj.data.vertices)]
        start += len(obj.data.vertices)
        keys = obj.data.shape_keys.key_blocks if obj.data.shape_keys else ()
        if shape not in keys:
            continue
        turn = (rig.matrix_world.inverted() @ obj.matrix_world).to_3x3().inverted()
        for i, away in enumerate(own):
            keys[shape].data[i].co = keys[start_from].data[i].co + turn @ Vector((away / s).tolist())


def lying(rig, name, t, gp):
    """How much of its lying shape a skirt has at t (0..1) of a clip; the rest is the pressed one's."""
    if name == "Sleep":
        return 1.0
    slides = solved(rig, gp).move(name)[round(t * lie_moves.COUNT)][2] if name in SECONDS else {}
    return sum(float(slides[shape][0]) for shape in (LYING, DRAWN) if shape in slides)


def bed_shapes(rig, name, times, gp):
    """{shape: its values at some times (0..1) of a clip} of the shapes that come on top of those two while one lies down and gets up (lie_fit.py)."""
    if not any("lie_hair" in obj for obj in clip_kit._meshes(rig)):
        return {}
    seconds = SECONDS.get(name, 0.0)
    who = solved(rig, gp)
    keyed = [lie_fit.curves(name, t * seconds) for t in times]
    return {shape: [on[shape] for on in keyed] for shape in who.beds}


def turns_of(rig):
    """{bone: turn} of the pose the rig is in, about the axes as at rest."""
    out = {}
    for pb in rig.pose.bones:
        rest = pb.bone.matrix_local.to_3x3()
        out[pb.name] = np.array(rest @ pb.rotation_quaternion.to_matrix() @ rest.inverted())
    return out


def person(rig, gp):
    s = rig.scale.x
    fit = gp_seat.fit(rig, gp)
    gp.reset(rig)
    base = turns_of(rig)
    gp.seated(rig, 0.0)
    bpy.context.view_layer.update()
    sit = turns_of(rig), np.array(rig.pose.bones["pelvis"].head * s)
    gp.reset(rig)
    lids = {name: (np.array(rig.data.bones[name].matrix_local.col[0][:3]), rig.get("eyelid_turn", 0.0)) for name in ("eyelid_l", "eyelid_r") if name in rig.data.bones}
    return lie_sleep.Person(body(rig), base, sit, -(fit["chair"] + gp_seat.SEAT_FRONT), people_tuck.read(rig, s), lids)


def put(rig, pose):
    """Give the rig a solved pose: (turns, where the hips are, slides)."""
    turns, hips, slides = pose
    s = rig.scale.x
    for pb in rig.pose.bones:
        rest = pb.bone.matrix_local.to_3x3()
        pb.rotation_quaternion = (rest.inverted() @ Matrix(turns.get(pb.name, np.eye(3)).tolist()) @ rest).to_quaternion()
        pb.scale = (1, 1, 1)
        slide = hips / s - np.array(pb.bone.head_local) if pb.name == "pelvis" else slides.get(pb.name, np.zeros(3)) / s
        pb.location = rest.inverted() @ Vector(slide.tolist())
    clip_kit.update()


def sleep(rig, t, gp):
    """Lying asleep on the back: two slow breaths a loop, nothing else moves."""
    put(rig, solved(rig, gp).asleep(.5 - .5 * math.cos(2 * math.pi * BREATHS * t)))


def play(rig, t, gp, name):
    """Pose the rig at t (0..1) of LieDown or GetUp."""
    put(rig, solved(rig, gp).move(name)[round(t * lie_moves.COUNT)])


def clips(gp):
    """{name: (pose(rig, t), frames)} as gp_clips.SLEEP has them; gp: gp_clips' own names."""
    out = {name: (lambda rig, t, name=name: play(rig, t, gp, name), lie_moves.COUNT) for name in SECONDS}
    out["Sleep"] = (lambda rig, t: sleep(rig, t, gp), round(LOOP * FPS))
    return out


ABOUT = {
    "what": "How each person lies down on a bed, sleeps and gets up, one entry per model id. Clips LieDown (once), Sleep (loop) and GetUp (once).",
    "chain": "SitDown, Sit (on the bed's side), LieDown, Sleep, GetUp, Sit, StandUp: each clip starts on the last pose of the one before",
    "units": "metres in the world, at the model's own size; the root is the Sit root (sit_moves.json) and never moves",
    "direction": "sitting, the bed is behind the person and its headboard on their LEFT (+x in the GLB, +z is the way they face). They swing the legs up "
                 "to their right and lie on the back with the head toward +x. Not mirrored.",
    "surface": "the height the clips lie on. For a mattress of another height, move the root up by (mattress height - surface) before LieDown and back "
               "after GetUp (or during the clips' first and last second).",
    "pillow": "the pillow's top over the surface",
    "edge": "the bed's side edge, measured forward from the root",
    "lie": "the line the body lies along, measured BACK from the root (negative z in the GLB)",
    "head": "the middle of the sleeping head, toward the person's left (+x) from the root: put the pillow's middle there",
    "feet": "the far end of the feet, toward the person's right (-x) from the root; head side end: top (hat or hair included)",
    "length": "the sleeper from the far end of the feet to the top of the head, the clear bed length they need: over about 1.9 give them a longer bed (2.4 m clear for GP_Nordic_03, which holds every one)",
    "shape": "only on who wears a skirt: the shape key that lays it on the legs and the bed. LieDown brings it in as \"Seated\" goes, Sleep holds it, GetUp "
             "takes it back; every other clip keys it 0",
    "open_front": "only on who wears a coat or robe open in front: asleep it parts over the legs",
    "cover": "what a blanket over the sleeper must pass over, over the surface: hip, shoulder, feet (toes), the highest of the body but the head (all), "
             "and width: from the lie line toward the edge (+z) and toward the wall side (-z)",
}


def cover(who):
    """What a blanket has to pass over: metres from the lying surface, the most over every outfit; and how far head and feet reach."""
    own = who.person.body
    turns, hips, slides = who.asleep()
    posed = own.pose(turns, hips, slides)
    points = own.skin(posed)
    trunk = ~own.of("Head", "neck", "Eye", "eyelid")
    hip, shoulder = (own.head_of(posed, name) for name in ("pelvis", "upperarm_l"))

    def high(mask):
        return round(float(points[mask, 2].max()) - lie_sleep.SURFACE, 3)

    def band(low, up):
        return trunk & (points[:, 0] >= low) & (points[:, 0] <= up)

    found = {"hip": high(band(hip[0] - .12, hip[0] + .12)), "shoulder": high(band(shoulder[0] - .12, shoulder[0] + .08)), "feet": high(own.of("foot", "ball")),
             "all": high(trunk), "width": [round(float(hip[1] - points[trunk, 1].min()), 3), round(float(points[trunk, 1].max() - hip[1]), 3)]}
    return found, float(points[:, 0].min()), float(points[:, 0].max()), float(points[own.of("Head"), 0].mean())


def record(rig, gp, who):
    """Write what a game needs about this person's lying into art/data/lie_moves.json, under its model id."""
    kept = solved(rig, gp)
    over, feet, top, head = cover(kept)
    data = json.loads(DATA.read_text(encoding="utf-8")) if DATA.exists() else {}
    data[who] = {"surface": lie_sleep.SURFACE, "pillow": lie_sleep.PILLOW, "edge": round(-kept.person.edge, 3), "lie": round(float(kept.lie["hip"][1]), 3),
                 "head": round(head, 3), "feet": round(-feet, 3), "top": round(top, 3), "length": round(top - feet, 3), "cover": over}
    if kept.person.body.settled is not None:
        data[who]["shape"] = LYING
    if any(json.loads(obj["skirt"]).get("open") for obj in clip_kit._meshes(rig) if "skirt" in obj):
        data[who]["open_front"] = True
    data["_about"] = ABOUT
    DATA.write_text(json.dumps(dict(sorted(data.items(), key=lambda item: (item[0] != "_about", item[0]))), indent=1) + "\n", encoding="utf-8", newline="\n")
