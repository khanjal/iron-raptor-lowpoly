"""The closet: one body of the people kit with every garment it can wear, each a skinned mesh of its own on the one rig, for a game that lets people dress.

Nothing in it depends on anything else being worn: a top brings the bare arms and neck that show beside it, a bottom the bare legs, shoes the feet, so one
mesh of each slot is always a whole person and no skin has to be hidden. Three things make any top go with any bottom and any jacket:

* a top or jacket that hangs over the waistband stands ROOM further off below the ribs, so that a belt is always under it;
* a jacket is always cut with the room a loose top needs;
* nothing is left out for being covered (kit_people.under_cloth is for people who never change).

Slots, garments and ready-made outfits are in kit_closet_list.py. Each slot has swatches of its own (POOLS there), because a game repaints by swatch."""

import json
import math

import bpy

import common
import fresh_people
import gp_clips
import gp_seat
import humanoid_rig
import kit_body
import kit_hands_fine
import kit_people
import kit_pieces
import people_lids
import quadruped_rig
from kit_body import HEAD_SIZE
from kit_closet_list import BODIES, BODY, CLOSET, CONTEXT, HAIR, LOOSE, OUTFITS, SKIN, SLOTS, mesh_name
from kit_pieces import TOP_EASE
from kit_wardrobe_tops import surface_y

ROOM, ROOM_FROM, ROOM_TO = .010, 1.10, 1.20      # how much further out cloth over the waistband hangs, and the heights the extra fades out between
CUFF, OPENING, COLLAR = .62, .150, 1.51           # what shows of a top under a jacket: past here on the arm, this near the middle in front, above this
HIPS = 1.0                                       # skin below this height and nearer the middle than a hand belongs to the legs
LAP_SIDE = .020                                   # how far past the thigh a sitter's skirt reaches at the sides
LAP_TOP, LAP_CLOTH, LINING = .92, .006, .004       # a sitter's lap: below this height a skirt lies this near the thigh, and its inside this much nearer
HAIR_OUT, HAIR_FROM = .022, 1.60                   # how much further back long hair hangs, in full from .08 below this height
HOOD_FROM, HOOD_WIDE, HOOD_DEEP = 1.33, .12, .070  # a hood on the back: its lowest height, its half width, and the depth it can only come near
EAR = .010                                         # how much further out the ears on a hood lie
WRIST, ANKLE = .71, .101                        # where the hand and the foot begin


def roomy(figure):
    """Make the figure's torso rings stand ROOM further off round the waist."""
    plain = type(figure).torso_skin

    def torso_skin(z, ease=0.0):
        share = max(0.0, min(1.0, (ROOM_TO - z) / (ROOM_TO - ROOM_FROM)))
        return plain(figure, z, ease + ROOM * share)

    figure.torso_skin = torso_skin


def zone(figure, face):
    """The slot that brings this face of the skin below the head."""
    middle = [sum(figure.s.verts[v][axis] for v in face) / len(face) for axis in range(3)]
    if abs(middle[0]) > WRIST:
        return BODY
    if middle[2] > HIPS:
        return "Top"
    return "Bottom" if middle[2] > ANKLE else None


def repaint(figure, first, garment):
    """Give the faces from number first on, and the details cut into them, the swatches the garment has here for the piece's own fixed ones."""
    new = {old: swatch for old, (_name, swatch) in garment.repaint.items()}
    figure.s.colours[first:] = [new.get(swatch, swatch) for swatch in figure.s.colours[first:]]
    figure.s.inlays = [(span, outline, new.get(swatch, swatch), *rest) for span, outline, swatch, *rest in figure.s.inlays]


def points(figure, first):
    """The numbers of the vertices of the faces from number first on."""
    return {at for face in figure.s.faces[first:] for at in face}


def clear_hoods(figure, first):
    """Hang the hair that falls down the back (faces from number first on) a little further out, outside a hood that lies there."""
    for at in points(figure, first):
        point = figure.s.verts[at]
        if point.y > figure.lean(point.z):
            point.y += HAIR_OUT * max(0.0, min(1.0, (HAIR_FROM - point.z) / .08))


def flatten_hood(figure, first, main):
    """Press a hood (in the faces from number first on) flatter against the back, so that long hair hangs over it. Ears on it, whose colour is not the
    garment's main one, stay a little proud of it."""
    ears = {at for face, swatch in zip(figure.s.faces[first:], figure.s.colours[first:]) if swatch != main for at in face}
    for at in points(figure, first):
        point = figure.s.verts[at]
        if point.z > HOOD_FROM and abs(point.x) < HOOD_WIDE and point.y > figure.lean(point.z):
            back = surface_y(figure, abs(point.x), point.z, 1, TOP_EASE)
            if point.y > back:
                point.y = back + (point.y - back) * HOOD_DEEP / (HOOD_DEEP + point.y - back) + (EAR if at in ears else 0.0)


def put_on(figure, head, slot, garment, made):
    """Draw a garment's piece on a bare figure, in the garment's colours and with the room it leaves the others."""
    first = len(figure.s.faces)
    figure.hangs = False
    if made.layer in (kit_pieces.LAYERS["top"], kit_pieces.LAYERS["outer"]):
        roomy(figure)
    figure.s.layer = 1
    made.draw(figure, head)
    figure.s.layer = 0
    repaint(figure, first, garment)
    if slot == "Hair":
        clear_hoods(figure, first)
    if garment.hooded:
        flatten_hood(figure, first, garment.colours()[0][1])
    if figure.hangs:
        figure.loose.add(1)


def draw(body, slot, garment):
    """The figure of a body with one garment drawn on it (None: the body itself), everything else hidden."""
    made = garment.make() if garment else None
    around = [(LOOSE if slot == "Outer" and other == "Top" else made_of)() for other, made_of in CONTEXT.items() if other != slot]
    pieces = [*([made] if made else []), *around]
    role = kit_people.builds.region_mf("Farmer", body.build)
    figure = kit_people.Worn(body.base, role, pieces).figure
    figure.draws_hand = kit_hands_fine.hand
    head = figure.face({"skin": SKIN, "brow": body.brow, "mouth": "meat_red", "face": body.face})
    head["hat"] = kit_pieces.NO_HAT
    skull = len(figure.s.faces)
    figure.skin_body(SKIN, head["chin"])
    skin = len(figure.s.faces)
    figure.s.colours = [(garment and garment.socks or SKIN) if at >= skull and swatch == kit_body.SOCK else swatch for at, swatch in enumerate(figure.s.colours)]
    figure.loose = set()
    if made:
        put_on(figure, head, slot, garment, made)
    own = BODY if not garment else slot
    shown = {i for i in range(skull, skin) if zone(figure, figure.s.faces[i]) == own}          # (shoes bring none: what they leave bare is theirs)
    shown |= set(range(skin, len(figure.s.faces))) if garment else set(range(skull))
    figure.hidden = (set(range(len(figure.s.faces))) - shown) | (set() if garment else figure.hidden)
    return figure


def mesh_of(body, slot, garment, coll, rig, under=False):
    """One garment (or the body) as a mesh bound to the rig. under: a top cut down to what a jacket lets show of it."""
    figure = draw(body, slot, garment)
    if under:
        figure.hidden |= set(range(len(figure.s.faces))) - under_jacket(figure)
    grow = HEAD_SIZE[body.base]
    figure.s.grow_head(grow)
    if not garment:
        humanoid_rig.add_eyes(rig, fresh_people.grown_eyes(figure.eyes, grow))
        people_lids.bones(rig, figure.lids, grow)
        humanoid_rig.add_hand_slots(rig)
    mesh = figure.s.make(mesh_name(slot, garment) + (UNDER if under else ""), coll, figure.hidden)
    mesh.data.validate()                          # (a detail cut along an edge can leave a sliver without area twice)
    quadruped_rig.bind(mesh, rig)
    kit_people.flatten_seat(mesh, figure.loose)
    if slot == "Bottom" and figure.loose:
        lay_lap(figure, mesh)
    return mesh


def lay_lap(figure, mesh):
    """Press a skirt onto the thighs in its shape "Seated": its front lies on the lap, so that the hands rest on it and not in it, and its sides stay near
    the thighs in place of standing out like a tray."""
    key = mesh.data.shape_keys.key_blocks[gp_seat.SHAPE]
    for vertex in mesh.data.vertices:
        x, y, z = vertex.co
        share = min(1.0, (LAP_TOP - z) / .08)
        if share <= 0:
            continue
        middle, across, deep = figure.leg_at(z)
        side = figure.leg_x() + across + LAP_SIDE
        if abs(x) > side:
            key.data[vertex.index].co.x = math.copysign(abs(x) + share * (side - abs(x)), x)
        front = middle - deep - LAP_CLOTH + (LINING if vertex.normal.y > 0 else 0.0)
        if y < front:
            key.data[vertex.index].co.y = y + share * (front - y)


def under_jacket(figure):
    """The faces of a top that a sleeved jacket leaves to be seen: the front in its opening, the collar, and the ends of the arms."""
    shown = set()
    for number, face in enumerate(figure.s.faces):
        x, y, z = (sum(figure.s.verts[v][axis] for v in face) / len(face) for axis in range(3))
        if abs(x) > CUFF or (abs(x) < OPENING and y < figure.lean(z)) or (z > COLLAR and abs(x) < OPENING * .6):
            shown.add(number)
    return shown


def sitter(body, coll, rig):
    """One whole person in plain clothes on the rig, for the clips to be measured on; returns (mesh, the scale that gives the body its height)."""
    recipe = {"height": body.height, "role": "Farmer", "mf": body.build, "base": body.base, "hand": kit_hands_fine.hand,
              "look": {"skin": SKIN, "brow": body.brow, "mouth": "meat_red", "face": body.face},
              "pieces": [kit_people.WEAR["short_hair"](), *((LOOSE if slot == "Top" else make)() for slot, make in CONTEXT.items())]}
    return kit_people.add_mesh(recipe, "Sitter", coll, rig)


def garments(only=None):
    """(slot, garment) of the whole closet in the viewer's order, or of a part of it. only: {slot: labels}."""
    return [(slot, garment) for slot in SLOTS for garment in CLOSET[slot] if not only or garment.label in only.get(slot, ())]


def goes_under(slot, garment):
    """Whether a garment has a second mesh for wearing under a sleeved jacket."""
    return slot == "Top" and "Outer" not in garment.without


def sleeved(slot, garment):
    """Whether a garment is a jacket with sleeves, under which a top shows by its second mesh."""
    return slot == "Outer" and bool(garment.make().covers)


def build_into(key, coll, clips, only=None):
    """One body with its closet in the given collection, its clips keyed; returns its rig. The clips are measured and keyed on a plainly dressed person
    (a closet has no one sole, seat or lap), who then makes way for the garments; each of those gets the seat's press and keys it in every clip."""
    body = BODIES[key]
    rig = humanoid_rig.build(f"{body.id}_Rig", coll)
    plain, scale = sitter(body, coll, rig)
    rig.scale = (scale, scale, scale)
    rig["soft_seat"] = rig["sparse_shapes"] = rig["compact"] = True          # (common.export_glb: most meshes have a shape that moves few points)
    rig["soft_belly"] = body.soft_belly
    for clip in clips:
        fresh_people.key_clip(rig, clip, *gp_clips.CLIPS[clip])
    bpy.data.objects.remove(plain, do_unlink=True)
    mesh_of(body, BODY, None, coll, rig)
    worn = OUTFITS[body.starts]
    for order, (slot, garment) in enumerate(garments(only)):
        mesh = mesh_of(body, slot, garment, coll, rig)
        mesh["option_group"], mesh["option"], mesh["option_order"] = SLOTS[slot].label, garment.label, order
        mesh["option_default"] = worn.get(slot) == garment.label
        if sleeved(slot, garment):
            mesh["covers"] = True
        if garment.without:
            mesh["without"] = [SLOTS[other].label for other in garment.without]
        if SLOTS[slot].none:
            mesh["option_none"] = SLOTS[slot].none
        if goes_under(slot, garment):
            mesh_of(body, slot, garment, coll, rig, under=True)["tucked"] = mesh.name
    press(rig)
    for clip in clips:
        fresh_people.key_pressed(rig, clip, gp_clips.CLIPS[clip][1])
    return rig


def press(rig):
    """The seat's press on every mesh, and the shape "Seated" on those it leaves alone, so that a game can drive one shape on everything worn."""
    gp_clips.reset(rig)
    gp_clips.seated(rig, 0.0)
    gp_seat._press_seat(rig, gp_seat.read(rig)["chair"])
    gp_clips.reset(rig)
    for mesh in (child for child in rig.children if child.type == "MESH"):
        if mesh.data.shape_keys is None:
            mesh.shape_key_add(name="Basis", from_mix=False)
        if gp_seat.SHAPE not in mesh.data.shape_keys.key_blocks:
            mesh.shape_key_add(name=gp_seat.SHAPE, from_mix=False).value = 0.0


LIST = common.REPO / "site" / "wardrobe.json"
UNDER = "_Under"                    # added to the name of a top's second mesh
ABOUT = {
    "what": "The garments in the GP_Wardrobe_* models, for a game that dresses people: show the mesh Body and one mesh of each slot, hide the others.",
    "skin": "Each top brings the bare neck and arms beside it, each bottom the bare legs, each pair of shoes the feet: no skin has to be hidden.",
    "body": "mesh: the body's own, always shown. Nails are lighter than the skin: a game that repaints the skin gives them a lighter tone of it, or any color. Stubble is a shade between the skin and the hair.",
    "slots": "none: what wearing nothing in the slot is called; null where one garment must always be shown.",
    "garments": "mesh: its node in every body's GLB. colors: its parts with their place in the palette (row x 16 + column), the main one first. "
                "No swatch is used in two slots. without: slots to leave empty with it. A jacket with sleeves has sleeves: true; with it show a top's mesh "
                "named in under, in place of its own.",
    "seated": "Every mesh has the shape key Seated, which the Sit clip drives.",
}


def listing():
    """The closet as data: what site/wardrobe.json holds."""
    def colours(parts):
        return [{"part": name, "swatch": common.swatch_index(swatch), "hex": f"#{common.PALETTE[common.swatch_index(swatch)][1]}"} for name, swatch in parts]

    return {
        "_about": ABOUT,
        "bodies": [{"id": body.id, "label": body.label, "height": body.height, "starts": body.starts} for body in BODIES.values()],
        "body": {"mesh": BODY, "colors": colours([("Skin", SKIN), ("Hair", HAIR), ("Nails", kit_hands_fine.NAIL)])},
        "slots": [{"slot": slot, "label": about.label, "none": about.none} for slot, about in SLOTS.items()],
        "garments": [{"slot": slot, "label": garment.label, "mesh": mesh_name(slot, garment), "colors": colours(garment.colours()),
                      **({"under": mesh_name(slot, garment) + UNDER} if goes_under(slot, garment) else {}),
                      **({"sleeves": True} if sleeved(slot, garment) else {}),
                      **({"without": list(garment.without)} if garment.without else {})} for slot, garment in garments()],
        "outfits": [{"label": label, "wears": {slot: mesh_name(slot, found(slot, name)) for slot, name in worn.items()}} for label, worn in OUTFITS.items()],
    }


def found(slot, label):
    """The garment of a slot with this label."""
    return next(garment for garment in CLOSET[slot] if garment.label == label)


def write_listing():
    LIST.write_text(json.dumps(listing(), indent=1) + "\n", encoding="utf-8", newline="\n")
