"""The golden (Syrian) hamster, drawn four times its real size in centimetres for quadruped_builder.py and shrunk after its clips are keyed (finish()), so that
the builder's centimetre tolerances (skin weights, snapping) suit a 13 cm animal. species.py puts it among the species.

Parts (drawn size; what each touches): a plump egg of a trunk and neck in one skin (44 x 25 x 25); a big head (17 long, 20 wide, full cheeks) sunk into the front
of it; two round thin ears on the head's upper sides; bead eyes with a highlight set wide in the head; a pink nose and a mouth line on the muzzle; four very short
legs whose tops are inside the trunk, each with four fingers on the floor; a stub tail grown out of the rump.

The real sizes: docs/assets/briefs/animals.md.
"""

import math
import runpy
from contextlib import contextmanager

import farm_heads as fh
import pet_shapes as ps
import species_critters as critters
import species_farm as farm

DRAWN = 4.0                              # the drawing is this many times the real hamster
IDLE_FRAMES = 96                         # quadruped_idle.py's loop
STRIPE = ((6.4, -0.4), (4.0, -2.4), (2.4, -4.8), (1.6, -7.2), (-0.4, -5.8), (0.4, -3.0), (2.2, -0.8), (5.0, 1.2))         # (along, up) on the head
GAIT = {"hamster": {"STRIDE_FRAMES": 14, "STRIDE_LENGTH": 0.04}}        # quick little steps: quadruped_walk.py's globals (drawn size)
# the head's cross-section, degrees from the top of its middle down to under it, and how far each point of it is puffed out: four points round each cheek
ROUND = ((0, 1.0), (25, 1.0), (48, 1.0), (70, 1.02), (88, 1.06), (106, 1.09), (128, 1.06), (152, 1.0), (180, 1.0))
WATER = 5                                # the point of a section where the belly's white starts
BREATH = 0.035                           # how far the chest swells, a share of its girth


def _ear(along, half, thick):
    """A ring of a left ear, `along` its own axis (which leans outwards), its hollow turned forward and out."""
    lean, turn = math.radians(40), math.radians(35)
    centre = (6.3 + math.sin(lean) * along, -11.2, 22.6 + math.cos(lean) * along)
    wide = (half * math.cos(lean) * math.cos(turn), half * math.sin(turn), -half * math.sin(lean) * math.cos(turn))
    return (centre, wide, (-thick * math.sin(turn), thick * math.cos(turn), 0))


def _section(along, half, top, bottom, water):
    """A station of the head's net: a round section with puffed cheeks, its WATER point set at `water` so the belly's white runs on from the trunk's."""
    middle, high = (top + bottom) / 2, (top - bottom) / 2
    out = [(half * puff * math.sin(math.radians(a)), along, middle + high * math.cos(math.radians(a))) for a, puff in ROUND]
    x, t, _ = out[WATER]
    out[WATER] = (x, t, water)
    return [(0.0, along, top), *out[1:-1], (0.0, along, bottom)]


def _striped(skin, net):
    """The head's skin with the dark cheek stripe cut into it: from behind the eye down and back to the chest, the same on both sides."""
    def make(p, coat, caps):
        loft = skin(p, coat, caps)

        def build(bm):
            from mathutils import Vector
            loft(bm)
            letters = bm.faces.layers.int.new("letter")
            for face, letter in zip(bm.faces, p.queue):
                face[letters] = ord(letter)
            tree = net.tree()
            for side in (1, -1):
                look = Vector((side, 0, 0))
                outline = [ps.on_surface(tree, (side * 7.0, *net.frame(0, t, u)[1:]), look)[0] for t, u in STRIPE]
                ps.emboss(bm, letters, [(outline, "D")], look)
            p.queue = [chr(face[letters]) for face in bm.faces]
        return build
    return make


def _head():
    f = fh.Frame(-10, 16.5, 0)                       # level: along the head is forward, out is up
    # nearly a ball: (along, half width, top, bottom, where the white starts)
    net = fh.Net(f, [_section(*s) for s in ((-5.0, 10.6, 9.6, -9.8, -5.6), (-1.0, 11.0, 9.9, -11.0, -5.6), (2.8, 10.6, 9.6, -10.8, -5.0), (5.8, 10.4, 9.0, -10.0, -3.4),
                                            (9.0, 8.6, 7.2, -8.0, -2.4), (11.8, 5.8, 4.6, -5.8, -1.2), (13.5, 3.0, 2.0, -3.4, -0.6))], (0, 0.0, 7.5))
    ear = [_ear(0.0, 1.5, 1.0), _ear(1.7, 2.1, 1.45), _ear(3.3, 1.95, 1.4), _ear(4.3, 0.95, 0.7)]
    mouth = [([(0, 13.55, -0.4), (0, 13.55, -1.9)], (0, 1, 0), 0.45), ([(0, 13.5, -1.8), (1.2, 12.9, -2.6)], (0.4, 1, -0.3), 0.45)]
    more = [fh.ears(ear, ["OI", "OI", "OI"]),
            farm._pebbles("nose", [((0, -23.6, 17.2), (1.25, 0.9, 0.85))], "P", ["Head"]),
            fh.seam("mouth", f, mouth, "K")]
    coat = ["AAAAAWWW", "AAAAAWWW", "AAAAAWWW", "AAAAMWWW", "AAAMMWWW", "AMMMMMWW"]
    net.skin = _striped(net.skin, net)
    eyes = fh.eyes(f, (6.4, 8.2, 2.8), (0.68, 0.71, 0.18), (1.8, 1.9), rim=0.25, rim_c="K", dome=0.75, iris="E", pupil=(0.0, 0.0), glint=0.36, clear=True)
    return {"net": net, "ears": ear, "more": more, "eyes": eyes, "coat": coat, "caps": "AM"}


def _drawing(head):
    return {
        "body": farm._trunk([(-13, 24, 7, 8, 0.45, 0.66, 0.34), (-6, 26.5, 3.6, 11, 0.36, 0.64, 0.34), (2, 27.5, 3, 12.3, 0.36, 0.62, 0.34),
                             (10, 26.5, 3, 12.4, 0.36, 0.62, 0.34), (17, 23.5, 3.8, 11, 0.36, 0.66, 0.34), (24, 14, 8, 4, 0.45, 0.66, 0.34)]),
        "hide": [((-12, 22), (-12.5, 8), 7.0, 0.5, 0.70, 0.36), ((-4, 27.0), (-5, 1.8), 11.8, 0.36, 0.64, 0.34),
                 ((3, 27.4), (3, 1.8), 12.4, 0.36, 0.62, 0.34), ((10, 26.8), (10, 1.8), 12.5, 0.36, 0.62, 0.34), ((17, 23.8), (17, 2.6), 11.2, 0.38, 0.66, 0.34),
                 ((22, 18.6), (21.2, 4.8), 8.2, 0.42, 0.68, 0.30), ((24.6, 13.8), (23.6, 8), 3.6, 0.45, 0.66, 0.34)],
        "muscles": ((13.0, 10.0, 6.0, 7.5, 2.4),),          # the haunch
        "neck": [(-7, 14, 8, 10, 10), (-10, 15.5, 7, 9, 10), (-12, 16.5, 6, 8, 10)],
        "tail": [(22.5, 11, 1.8), (24.8, 10.8, 1.6), (26.4, 11.1, 1.2), (27.6, 11.6, 0.5)],
        "net": head["net"], "head": head["net"].rings(), "ears": head["ears"], "eyes": head["eyes"],
        "mouth": "own", "feet": "hoof", "gait_leg": 8.0,
        "more": head["more"] + [critters._digits("fingers", (("Front", 6.6, -12.9, 0.5), ("Hind", 8.0, 8.4, 0.5)), (-1.45, -0.48, 0.48, 1.45), (0.46, 1.1, 0.48), "F")],
        **farm._legs(6.6, -9, [(9, 0.8, 2.8, 3.2), (6.4, 0.5, 2.8, 3.0), (4.4, 0.3, 2.3, 2.5), (3.0, 0, 1.9, 2.1), (1.9, -0.3, 1.8, 2.0), (0.9, -1.2, 2.2, 2.9),
                               (0, -1.2, 2.3, 3.0)],
                     8.4, 13, [(17, 1.0, 1.6, 2.2, -2.8), (14, 0.4, 3.6, 4.8, -0.2), (9.6, -0.4, 4.7, 6.4, 1.0), (5.4, -1.0, 3.7, 4.8, 0.7), (2.8, -0.2, 2.2, 2.6),
                               (1.8, 0.8, 1.9, 2.2), (0.9, -1.4, 2.3, 3.5), (0, -1.4, 2.4, 3.8)], roots=(1, 1)),
    }


def _hamster():
    head = _head()
    # the hide's rows: top, upper bevel, side, lower bevel, bottom; "N" is the belt round the middle, the coat's own colour until a banded paint takes it
    plain, belt = "AAAWW", "NNNWW"
    coat = {"hide": [plain] * 2 + [belt] * 2 + [plain] * 2, "body": ["A"] * 5, "neck": ["A"] * 2, "head": head["coat"], "head_caps": head["caps"],
            "front": ["A"] * 4 + ["F"] * 2, "hind": ["A"] * 4 + ["F"] * 3, "tail": ["A", "A", "F"]}
    colours = {"A": "tan", "N": "tan_b", "W": "paint_white", "M": "white_b", "D": "dark_brown", "K": "black", "E": "black_b", "F": "skin_pale",
               "P": "pink", "O": "teddy", "I": "fabric_pink", "H": "enamel_white"}
    return dict(ps.pet("Hamster", colours, _drawing(head), coat), flat_paw=True, even_walk=False)


SMALL = {"hamster": _hamster()}


def _bump(t, centre, width):
    d = (t - centre + 0.5) % 1.0 - 0.5
    return math.exp(-(d * d) / (2 * width * width))


def _turns(bone, axis, t):
    """Degrees added to the idle's pose at loop time t: a look to each side, and a quick sniff of the nose."""
    look = _bump(t, 0.36, 0.07) - _bump(t, 0.78, 0.07)
    if axis == 2:
        return {"Neck2": 13.0, "Head": 16.0}[bone] * look
    sniff = _bump(t, 0.12, 0.045) + _bump(t, 0.58, 0.04)
    return 6.0 * sniff * math.sin(math.tau * 18 * t) if bone == "Head" else 0.0


def _curves(action):
    return [c for layer in action.layers for strip in layer.strips for bag in strip.channelbags for c in bag.fcurves]


def _busier_idle(rig, action):
    """Add the look and the sniff to the idle's keys, and a breath that swells the flanks: the spine bone swells and the chest undoes it, so the feet stay."""
    for curve in _curves(action):
        for bone in ("Head", "Neck2"):
            if curve.data_path == f'pose.bones["{bone}"].rotation_euler' and curve.array_index in (0, 2):
                for key in curve.keyframe_points:
                    t = ((key.co.x - 1) % IDLE_FRAMES) / IDLE_FRAMES
                    add = math.radians(_turns(bone, curve.array_index, t))
                    key.co.y += add
                    key.handle_left.y += add
                    key.handle_right.y += add
    rig.animation_data.action = action
    for frame in range(1, IDLE_FRAMES + 2, 2):
        swell = 1.0 + BREATH * (0.5 - 0.5 * math.cos(math.tau * 3 * (frame - 1) / IDLE_FRAMES))
        for name, k in (("Spine", swell), ("Chest", 1.0 / swell)):
            rig.pose.bones[name].scale = (k, 1.0, k)
            rig.pose.bones[name].keyframe_insert("scale", frame=frame)
            rig.pose.bones[name].scale = (1.0, 1.0, 1.0)
    rig.animation_data.action = None


def _moves(actions):
    """Every key of the clips that moves a bone (its location curves)."""
    return [key for action in actions for curve in _curves(action) if curve.data_path.endswith(".location") for key in curve.keyframe_points]


def _resize(rig, mesh, actions, factor):
    """Skin, bones and the clips' moves at `factor` times their size (mesh None: the bones and clips only)."""
    import bpy
    from mathutils import Matrix
    scale = Matrix.Scale(factor, 4)
    if mesh is not None:
        mesh.data.transform(scale)
    rig.data.transform(scale)
    for key in _moves(actions):
        for point in (key.co, key.handle_left, key.handle_right):
            point.y *= factor
    rig.data.update_tag()                       # the pose still holds the old rest bones until the file is re-evaluated: an export would write those
    bpy.context.view_layer.update()


@contextmanager
def real_size(key, rig, mesh=None, actions=()):
    """The species `key` at its real size for as long as an export takes, then as drawn again (the clip scripts work on the drawn size). Others are left alone."""
    factor = 1.0 / DRAWN if key in SMALL else None
    if factor:
        _resize(rig, mesh, actions, factor)
    try:
        yield
    finally:
        if factor:
            _resize(rig, mesh, actions, DRAWN)


def finish(key, rig, mesh):
    """For a model whose clips are keyed and stashed (the site's GLB): the idle's own movements, then the whole animal at its real size, for good."""
    if key not in SMALL:
        return
    actions = {track.name: track.strips[0].action for track in rig.animation_data.nla_tracks}
    _busier_idle(rig, actions["Idle"])
    _resize(rig, mesh, actions.values(), 1.0 / DRAWN)


def run_clip(script, key, clip, init):
    """Run a clip script for gn_animal_clips.py. A small species gets its own gait, its idle's movements and an FBX at its real size."""
    if key not in SMALL:
        runpy.run_path(str(script), init_globals=init, run_name="__main__")
        return
    import bpy
    import common
    import quadruped_rig
    runpy.run_path(str(script), init_globals={**init, **GAIT.get(key, {}), "EXPORT": False, "KEEP": True}, run_name="__main__")
    if bpy.context.object is not None and bpy.context.object.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    rig = bpy.data.objects[init["RIG_NAME"]]
    action = rig.animation_data.action
    if clip == "idle":
        _busier_idle(rig, action)
        rig.animation_data.action = action
    if init.get("EXPORT", True):
        with real_size(key, rig, actions=[action]):
            common.export_anim_fbx(rig, f"Assets/Art/Global/Animals/Anims/{init['ANIM_PREFIX']}@{clip.capitalize()}.fbx", only_active=True)
    quadruped_rig.rest_pose(rig)
    rig.animation_data.action = None
    bpy.data.actions.remove(action)
