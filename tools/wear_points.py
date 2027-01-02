"""Work out where worn things go on each body, and write art/data/wear_points.json and wear_points_wardrobe.json.

    python tools/wear_points.py            (writes both tables)
    python tools/wear_points.py --check    (fails when a table is not what the bodies give)

For each body: wear point -> {"bone", "position" [x, y, z], "scale", "turn" [x, y, z, w]}, in the GLB's axes (Y up, front +Z), metres, in the body's rest
pose with its feet at 0. Load the body, leave it in its rest pose, put the item there, hang it on the bone, and then play the clips. A point that is missing is
one that body cannot wear (a hard hat or dark glasses are part of some bodies). The shapes that are fitted are in art/scripts/worn_forms.py.
On the wardrobe bodies (site/wardrobe.json) the place depends on what is worn, so their table has a level more: body -> mesh -> wear point. HAIR's points are under
the hair style that shows, or under the bare body's mesh without one; the face is always under the body's mesh; NECK, whose collar is the
top's with a jacket on too, is always under the top; OVER's points are under the jacket, or under the top without one (the top's own mesh, not its second one). Needs numpy."""

import functools
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "art" / "scripts"))
sys.path.insert(0, str(ROOT / "tools"))
import catalog_robots
import worn_forms as forms
from tests import glbrig

TABLE = ROOT / "art" / "data" / "wear_points.json"
WARDROBE, CLOSET = ROOT / "art" / "data" / "wear_points_wardrobe.json", ROOT / "site" / "wardrobe.json"
HAIR, NECK, OVER = ("hat", "brow", "ears", "top"), ("neck",), ("hang", "chest", "back", "wrist")
SKIN = ("face", "lobes")                       # on the bare head
NO_HAT = ("hat", "brow", "ears", "top")               # of a body whose own hat is part of it
# the bodies, and the points each one has no room for
BODIES = {"GP_FbiAgentF_01": (), "GP_FbiAgent_01": (), "GP_Mib_01": ("face",), "GP_Worker_01": NO_HAT, "GP_Waitress_01": (), "GP_Deputy_01": (), "GP_FarmerSpouse_01": (),
          "GP_Sheriff_01": NO_HAT, "GP_Farmer_01": NO_HAT, "GP_Grandparent_01": (*NO_HAT, "face", "lobes")}
# the robots, and the mesh of each that counts: what stands up from the crown comes off under a hat
ROBOTS = {name: name for name in catalog_robots.ROBOTS.values()}
HAT, EAR, EYE = .226, .140, .148              # heights over the chin in the people kit's head (kit_body.py), which every body's head is a scaling of
LOBE, LOBE_BACK = .117, .024                  # an earlobe's middle: over the chin, and behind the head bone
HEAD_BONE = .0076                             # and its head bone's height over the chin
TORSO = ("pelvis", "spine_01", "spine_02", "spine_03", "neck_01", "clavicle_l", "clavicle_r")
FREE = .05                                     # a hair band's ends are this far over its point
ROBOT_HAT = .195                               # the hat line of a robot, whose head has no hair: lower, where it is still wide
LAMP = .012                                    # how far a robot's eye may stand out between the rim of a pair of glasses and its lens
STRAIGHT = (0.0, 0.0, 0.0, 1.0)


@functools.lru_cache(maxsize=1)
def parts_of(name):
    """A GLB's meshes in the rest pose, {mesh: (corners, the bone each mostly follows, triangles)}, and where each bone starts."""
    doc, blob = glbrig.read(ROOT / "site" / "models" / f"{name}.glb")
    joints = [doc["nodes"][j]["name"] for j in doc["skins"][0]["joints"]]
    parts = {node["name"]: joined([primitive(doc, blob, prim, joints) for prim in doc["meshes"][node["mesh"]]["primitives"]]) for node in doc["nodes"] if "mesh" in node}
    binds = np.array(glbrig.accessor(doc, blob, doc["skins"][0]["inverseBindMatrices"])).reshape(-1, 4, 4).transpose(0, 2, 1)
    return parts, {joint: np.linalg.inv(bind)[:3, 3] for joint, bind in zip(joints, binds)}


def primitive(doc, blob, prim, joints):
    at, joint, weight = (np.array(glbrig.accessor(doc, blob, prim["attributes"][key])) for key in ("POSITION", "JOINTS_0", "WEIGHTS_0"))
    return at, np.array([joints[j[np.argmax(w)]] for j, w in zip(joint, weight)]), np.array(glbrig.accessor(doc, blob, prim["indices"])).reshape(-1, 3)


def joined(parts):
    """Several (corners, bones, triangles) as one."""
    points, bones, faces = zip(*parts)
    starts = np.cumsum([0, *(len(at) for at in points[:-1])])
    return np.concatenate(points), np.concatenate(bones), np.concatenate([face + start for face, start in zip(faces, starts)])


class BodyMesh:
    """A person's mesh in its rest pose, or of a wardrobe body the named meshes, with the bone each corner mostly follows."""

    def __init__(self, name, meshes=None):
        self.name = " ".join((name, *(meshes or ())))           # for a message
        parts, self.rest = parts_of(name)
        self.points, self.bones, self.faces = joined([parts[mesh] for mesh in meshes or parts])

    def of(self, bones):
        """The triangles (n, 3, 3) whose corners all follow these bones."""
        return self.points[self.faces[np.isin(self.bones, bones)[self.faces].all(1)]]


def ray(triangles, start, way):
    """How far along `way` the furthest surface is from `start`, or None."""
    a, ab, ac = triangles[:, 0], triangles[:, 1] - triangles[:, 0], triangles[:, 2] - triangles[:, 0]
    p = np.cross(way, ac)
    det = (ab * p).sum(1)
    ok = np.abs(det) > 1e-12
    inv = 1 / np.where(ok, det, 1)
    t = start - a
    u = (t * p).sum(1) * inv
    q = np.cross(t, ab)
    v = (q @ np.array(way, float)) * inv
    hit = ok & (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6)
    far = (ac * q).sum(1) * inv
    return float(far[hit].max()) if hit.any() else None


def cut(triangles, low):
    """The corners above the height `low`, with the points where edges cross it."""
    out = [triangles[triangles[:, :, 1] >= low]]
    for i in range(3):
        a, b = triangles[:, i], triangles[:, (i + 1) % 3]
        over = (a[:, 1] - low) * (b[:, 1] - low) < 0
        a, b = a[over], b[over]
        out.append(a + (b - a) * ((low - a[:, 1]) / (b[:, 1] - a[:, 1]))[:, None])
    return np.concatenate(out)


def halved(rows):
    """Rows with the middle of each two between them."""
    out = np.repeat(rows, 2, axis=0)[:-1]
    out[1::2] = (rows[:-1] + rows[1:]) / 2
    return out


def glb(point):
    """A point of worn_forms (front -Y, up Z) in a GLB's axes."""
    x, y, z = point
    return np.array((x, z, -y))


def spot(bone, at, scale=1.0, turn=STRAIGHT):
    return {"bone": bone, "position": [round(float(v), 4) for v in at], "scale": round(float(scale), 3), "turn": [round(float(v), 4) for v in turn]}


def about(axis, angle):
    """A turn of `angle` radians about an axis as a quaternion."""
    half = np.sin(angle / 2)
    return (*(half * np.array(axis, float)), np.cos(angle / 2))


def turned(points, turn):
    x, y, z, w = turn
    q = np.array((x, y, z))
    return points + 2 * np.cross(q, np.cross(q, points) + w * points)


# ------------------------------------------------------------------ the head
class Head:
    def __init__(self, body):
        self.body, self.skin = body, body.of(["Head"])
        bone, eye = body.rest["Head"], body.rest["Eye_L"]
        self.unit = (eye[1] - bone[1]) / (EYE - HEAD_BONE)
        self.chin, self.eye = eye[1] - EYE * self.unit, eye

    @property
    def robot(self):
        return self.body.name.split()[0] in ROBOTS

    @property
    def hat_line(self):
        return self.chin + (ROBOT_HAT if self.robot else HAT) * self.unit

    def hat(self):
        """The middle of the hair at the hat's line, and the least hat that holds all of it. A tail of hair behind is no part of it."""
        line = self.hat_line
        over = cut(self.skin, line)
        over = over[over[:, 2] > -.16 * self.unit]
        best = min((forms.head_need([(x, mid - z, y - line) for x, y, z in over]), mid) for mid in np.arange(-.03, .0301, .003))
        return spot("Head", (0, line, best[1]), best[0])

    def brow(self):
        """For what is open at the top (a visor, a wreath): as the hat, but fitted to the head only where it lies, and as far from it in front as behind."""
        line = self.hat_line
        over = np.concatenate([(ring := cut(self.skin, line + up))[ring[:, 1] < line + up + .001] for up in (0, .015, .030)])
        over = over[over[:, 2] > -.16 * self.unit]
        middle = (over[:, 2].max() + over[:, 2].min()) / 2
        return spot("Head", (0, line, middle), forms.head_need([(x, middle - z, 0) for x, _y, z in over]))

    def ears(self):
        """Between the ears. The band passes over the hair in the strip it stands in."""
        height, depth = self.chin + EAR * self.unit, self.body.rest["Head"][2] - .020 * self.unit
        strip = self.skin[(np.abs(self.skin[:, :, 2] - depth) < .03).any(1)]
        over = cut(strip, height)
        over = over[np.abs(over[:, 2] - depth) < .03]
        return spot("Head", (0, height, depth), forms.band_need([(x, y - height) for x, y, _z in over]))

    def top(self):
        """For a hair band: as the ears, but so far up that the band lies on the top of the hair."""
        ears = self.ears()["position"]
        over = [(x, ray(self.skin, np.array((x, 0.0, ears[2] + z)), (0, 1, 0))) for x in np.arange(-.2, .201, .008) for z in (-.01, .01)]
        over = [(x, y) for x, y in over if y is not None and y > ears[1]]
        crown, half = max(y for _x, y in over), max(abs(x) for x, _y in over)
        best = None
        for scale in np.arange(.80, 1.40, .01):
            for height in np.arange(ears[1] - .05, ears[1] + .05, .002):           # the lowest that the hair allows
                hair = [(x, y - height) for x, y in over if y > height + FREE * scale]
                if hair and forms.band_need(hair) <= scale * 1.03:       # (the band is that much larger than its room)
                    gap = height + forms.BAND_Z * scale - crown + forms.BAND_X * scale - half
                    best = min(best or (gap, height, scale), (gap, height, scale))
                    break
        if best is None:
            raise ValueError(f"{self.body.name}: no hair band goes over its hair")
        _gap, height, scale = best
        return spot("Head", (0, height, ears[2]), scale)

    def lobes(self):
        """Between the earlobes. The size puts an earring on the lobe's outer face, or on the hair that covers it."""
        height, depth = self.chin + LOBE * self.unit, self.body.rest["Head"][2] - LOBE_BACK * self.unit
        return spot("Head", (0, height, depth), ray(self.skin, np.array((0.0, height, depth)), (1, 0, 0)) / forms.LOBE_X)

    def face(self):
        """On the skin between the eyes, or as far forward as a robot's lamps."""
        height = self.eye[1]
        front = ray(self.skin, np.array((0.0, height, 0.0)), (0, 0, 1))
        if self.robot:
            front = max(front, self.body.of(["Eye_L", "Eye_R"])[:, :, 2].max() - LAMP)
        return spot("Head", (0, height, front), self.eye[0] / reference("eye"))


# ------------------------------------------------------------------ the body
class Trunk:
    def __init__(self, body):
        self.body, self.skin = body, body.of(TORSO)
        self.around = body.of((*TORSO, "upperarm_l", "upperarm_r"))
        self.throat = body.of((*TORSO, "Head"))
        self.base = body.rest["neck_01"][1] + .041                     # where the collar lies
        self.middle = body.rest["neck_01"][2]
        self.collar = self.front(0.0, -.015)

    def front(self, x, down):
        return ray(self.skin, np.array((x, self.base + down, 0.0)), (0, 0, 1))

    def rear(self, x, down):
        return -ray(self.skin, np.array((x, self.base + down, 0.0)), (0, 0, -1))

    def round(self):
        """The collar's size against the reference's. A neck that stoops forward is no thicker for it: its width sets the most."""
        wide = min(ray(self.throat, np.array((0.0, self.base + up, self.collar - .05)), (1, 0, 0)) or 1 for up in (.015, .030))
        return min((self.collar - self.middle) / reference("collar"), 1.15 * wide / reference("neck"))

    def neck(self):
        scale = self.round()
        return spot("spine_03", (0, self.base, self.collar - forms.NECK_Y * scale), scale)

    def sunk(self, points, ways, skin=None):
        """How deep the worst of these points lies under the body's surface, looking the way each faces; and the middle gap of the rest."""
        skin = self.around if skin is None else skin
        far = [ray(skin, p, w) for p, w in zip(points, ways)]
        deep = [d if d is not None and 0 < d < .09 else 0.0 for d in far]
        gaps = [.1 if d is None else min(-d, .1) for d in far if d is None or d < 0]
        return max(deep), float(np.mean(gaps)) if gaps else .1

    def hang(self):
        """A lanyard: turned and moved forward until it lies on the chest and no deeper."""
        scale = self.round()
        scale = (1 + scale) / 2                                        # a small neck still has a whole chest under it
        strand = halved(halved(np.array([glb(p) for p in forms.STRAND])))      # (the middle of a stretch can lie deeper than its ends)
        ways = halved(halved(np.array([glb(w) for w in forms.away(forms.STRAND, (0.0, -.02, -.12))])))
        card = np.array([glb(p) for p in forms.CARD])
        near = self.around[(self.around[:, :, 0].max(1) > 0) & (self.around[:, :, 2].max(1) > -.05)]      # the strand is the left one: the rest only takes time
        best = None
        for angle in np.radians(np.arange(-16, 16.1, 2)):
            turn = about((1, 0, 0), angle)
            points, faces = turned(strand * scale, turn), turned(ways, turn)
            for out in np.arange(-.05, .0301, .004):
                at = np.array((0, self.base, self.collar - forms.NECK_Y * scale + out))
                deep, gap = self.sunk(points[8:] + at, faces[8:], near)
                score = gap + 20 * max(0, deep - .0015)
                if best is None or score < best[0]:                    # (the card may hang free, but not in the cloth)
                    score += 20 * self.sunk(turned(card * scale, turn) + at, [(0, 0, 1)] * len(card), near)[0]
                if best is None or score < best[0]:
                    best = (score, at, turn)
        return spot("spine_03", best[1], scale, best[2])

    def chest(self):
        """The wearer's left breast, between a lanyard's strand and a pack's strap, where a name tag lies flat."""
        size = self.size()
        x, down = max(.078 * size, .068), -.190            # (on a jacket, past the edge of its lapel)
        at = np.array([(x + a, down + b, self.front(x + a, down + b)) for a, b in ((-.005, 0), (.022, 0), (0, -.012), (0, .012))])
        side, up = at[1] - at[0], at[3] - at[2]
        yaw = np.arctan2(-side[2], side[0])
        pitch = np.arctan2(up[2], up[1])
        turn = multiply(about((0, 1, 0), yaw), about((1, 0, 0), pitch))
        front = max(at[:, 2].mean(), self.front(x, down))
        return spot("spine_03", (x, self.base + down, front), 1.0, turn)

    def size(self):
        """The body's width under the arms against the reference's."""
        wide = ray(self.skin, np.array((0.0, self.base - .22, 0.0)), (1, 0, 0))
        return wide / reference("wide")

    def back(self):
        """The upper back at the height of the collar. The least size at which the straps clear the chest and shoulders."""
        rear = min(self.rear(x, down) for x in (0, .05, .1) for down in (-.10, -.15, -.20, -.25, -.30))
        straps = np.array([glb(p) for p in forms.STRAP])
        ways = np.array([glb(w) for w in forms.away(forms.STRAP, forms.STRAP_MIDDLE)])
        for scale in np.arange(.50, 1.45, .01):
            at = np.array((0, self.base, rear))
            if self.sunk(straps[3:-2] * scale + at, ways[3:-2])[0] < .003:
                return spot("spine_03", at, scale)
        raise ValueError(f"{self.body.name}: no pack's straps go round it")

    def wrist(self):
        """The middle of the left forearm just short of the hand, along the arm."""
        arm, hand = self.body.of(["lowerarm_l"]), self.body.rest["hand_l"]
        x = hand[0] - .004
        sides = [np.array(w, float) for w in ((0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
        up, down, front, rear = (ray(arm, np.array((x, hand[1], hand[2])), way) for way in sides)
        middle = (hand[1] + (up - down) / 2, hand[2] + (front - rear) / 2)
        return spot("lowerarm_l", (x, *middle), max(up + down, front + rear) / 2 / forms.WRIST)


def multiply(a, b):
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return (aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz)


_REFERENCE = {}


def reference(name):
    """A measurement of the body the items are sized for."""
    if not _REFERENCE:
        body = BodyMesh(forms.REFERENCE)
        trunk = Trunk(body)
        _REFERENCE.update(eye=body.rest["Eye_L"][0], neck=ray(trunk.throat, np.array((0.0, trunk.base + .030, trunk.collar - .05)), (1, 0, 0)), collar=trunk.collar - trunk.middle,
                          wide=ray(trunk.skin, np.array((0.0, trunk.base - .22, 0.0)), (1, 0, 0)))
    return _REFERENCE[name]


def points_of(body, wanted):
    """The rows of a BodyMesh for the wanted points, in the order they are asked for."""
    head, trunk = Head(body), Trunk(body) if set(wanted) & {*NECK, *OVER} else None
    return {point: getattr(head if point in (*HAIR, *SKIN) else trunk, point)() for point in wanted}


def whole_table():
    every = (*HAIR, *SKIN, *NECK, *OVER)
    people = {name: points_of(BodyMesh(name), [p for p in every if p not in without]) for name, without in BODIES.items()}
    return people | {name: points_of(BodyMesh(name, [mesh]), every) for name, mesh in ROBOTS.items()}


def closet_of(name):
    """A wardrobe body's rows for each hair style, top and jacket, and for the bare body."""
    closet = json.loads(CLOSET.read_text(encoding="utf-8"))
    bare = closet["body"]["mesh"]
    tops = [g for g in closet["garments"] if g["slot"] == "Top" and "Outer" not in g.get("without", ())]
    ties = [g["mesh"] for g in closet["garments"] if g["slot"] == "Tie"]
    rows = {bare: points_of(BodyMesh(name, [bare]), (*HAIR, *SKIN))}
    for garment in closet["garments"]:
        slot, mesh = garment["slot"], garment["mesh"]
        if slot == "Hair":
            rows[mesh] = points_of(BodyMesh(name, [bare, mesh]), (*HAIR, "lobes"))
        elif slot == "Top":
            rows[mesh] = points_of(BodyMesh(name, [bare, mesh]), (*NECK, *OVER))
            if "Tie" not in garment.get("without", ()):
                rows[mesh] |= points_of(BodyMesh(name, [bare, mesh, *ties]), ("hang",))               # what hangs there goes over the tie
        elif slot == "Outer":
            under = [top.get("under", top["mesh"]) if garment.get("sleeves") else top["mesh"] for top in tops]       # over all of them at once, so that what hangs there goes into none
            rows[mesh] = points_of(BodyMesh(name, [bare, *under, mesh]), OVER)
    return rows


def wardrobe_table():
    names = [body["id"] for body in json.loads(CLOSET.read_text(encoding="utf-8"))["bodies"]]
    with ProcessPoolExecutor() as pool:                                # a body takes up to a minute
        return dict(zip(names, pool.map(closet_of, names)))


def written(table, pad="  "):
    """The table as text, a line for each point."""
    rows = []
    for name, row in table.items():
        text = json.dumps(row) if "bone" in row else written(row, pad + "  ")
        rows.append(f'{pad}"{name}": {text}')
    return "{\n" + ",\n".join(rows) + f"\n{pad[2:]}}}"


def texts():
    """{file: what it should hold}"""
    return {TABLE: written(whole_table()) + "\n", WARDROBE: written(wardrobe_table()) + "\n"}


if __name__ == "__main__":
    wrong = [path for path, text in texts().items() if not path.exists() or path.read_text(encoding="utf-8") != text] if "--check" in sys.argv else []
    for path in wrong:
        print(f"{path.name}: out of date, run python tools/wear_points.py")
    if "--check" not in sys.argv:
        for path, text in texts().items():
            path.write_text(text, encoding="utf-8", newline="\n")
            print(f"{path.name}: written")
    elif not wrong:
        print("wear_points: up to date")
    sys.exit(1 if wrong else 0)
