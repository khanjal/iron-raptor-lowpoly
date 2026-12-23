"""The caged first-person hands on the map scanner: the left hand at its rim, the right forefinger on the map, by the method of
fp_hands_device.py. The device's GLB and .interactions.json are only read.

Run (headless bpy):  python art/scripts/fp_hand_cage_device.py --device out/fp/in/<device>.glb [--rim 0.013] [--render-only]
                         -> out/fp/poses_cage_device.json, out/fp/cage_scanner_{eyes,front,thumb}.png and the measurements
                     python art/scripts/fp_hand_cage_device.py --sheet   -> out/fp/new_scanner.png (needs Pillow, no Blender)
"""

import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fp_hands_device as hold      # noqa: E402  (the path comes first)
import fp_hands_views as base       # noqa: E402

OUT, SIZE = base.OUT, base.SIZE
SAVED = OUT / "poses_cage_device.json"
VIEWS = {"eyes": "from the eyes", "front": "from the front, over the far rim", "thumb": "the thumb on the rim"}


def sheet():
    from PIL import Image, ImageDraw
    whole = Image.new("RGB", (len(VIEWS) * SIZE, SIZE + 30), "white")
    pen = ImageDraw.Draw(whole)
    for n, (view, label) in enumerate(VIEWS.items()):
        whole.paste(Image.open(OUT / f"cage_scanner_{view}.png"), (n * SIZE, 30))
        pen.text((n * SIZE + 10, 8), label, fill="black", font_size=18)
    whole.save(OUT / "new_scanner.png")
    print("SHEET", OUT / "new_scanner.png")


def tapper(arm):
    """The caged pointing hand on the right, and the index tip's place from the wrist in the rest directions."""
    import fp_hand_cage as cage
    import fp_hands_pose as fp
    solved = json.loads(cage.POSES.read_text(encoding="utf-8"))["point"]
    pose = dict(arm.rest(), local=fp.mirrored_pose(fp.unpacked(solved))["local"])
    arm.finger(pose, "index", (6, 10, 8))
    end = fp.tip_end(arm, "index")
    return pose, arm.points(pose, [end])[end] - arm.head[f"hand_{arm.side}"]


def shoot(studio, device, left, right):
    from mathutils import Vector
    arm = studio.arms["l"]
    points = studio.pose("l", left)
    studio.pose("r", right)
    studio.side_light(1)
    z, camera = Vector((0, 0, 1)), studio.camera.data
    for view in VIEWS:
        studio.objects["r"].hide_render = view == "thumb"
        camera.clip_start, camera.clip_end, camera.sensor_width, camera.sensor_fit = .01, 20, 36, "AUTO"
        if view == "thumb":
            near = [points[i] for i in arm.digit_verts("thumb")]
            studio.frame(near, device.s * 1.0 + device.n * .35 + device.u * .45, device.n, 2.2)
        else:
            camera.lens = 18 / math.tan(math.radians(34 if view == "front" else 50) / 2)
            eye = device.at(-.40, 0, .17) if view == "front" else Vector()
            studio.aim(eye, device.c, z)
        studio.render(f"cage_scanner_{view}")


# ------------------------------------------------------------------------------------------------ carried flat, from below
UNDER = OUT / "poses_cage_under.json"
TILTS = (15, 20, 25, 30)                              # degrees of the device toward the eyes


def under_gap(device):
    """The room under the device at a point, m: negative once the point is up inside it."""
    def gap(p):
        v = p - device.c
        height = v.dot(device.n)
        flat = device.c + v - device.n * height
        hit = device.tree.ray_cast(flat - device.n * .2, device.n, .3)[0]
        dist = device.tree.find_nearest(p)[3]
        return -dist if hit is not None and height > (hit - device.c).dot(device.n) and height < .002 else dist
    return gap


def regions(arm):
    """The vertices of the palm's heel, of the ball of the thumb and of the hand under the knuckles."""
    wrist = arm.head["hand_l"]
    palm = arm.verts_of("palm", "arm")
    low = [i for i in palm if arm.skin.verts[i].z < wrist.z - .004]
    heel = [i for i in low if -.004 < arm.skin.verts[i].x - wrist.x < .024 and arm.skin.verts[i].y - wrist.y > -.008]
    ball = [i for i in low if .012 < arm.skin.verts[i].x - wrist.x < .055 and wrist.y - arm.skin.verts[i].y > .012] + arm.verts_of("thumb1")
    knuckles = [i for i in low if .055 < arm.skin.verts[i].x - wrist.x < .095]
    return {"heel": heel, "thumb ball": ball, "under the knuckles": knuckles}


def flatten_thumb(fp, arm):
    """The thumb's angles that spread it out to the side with nothing of it standing further out than the palm."""
    wrist = arm.head["hand_l"]
    ids = sorted(set(regions(arm)["thumb ball"]) | set(arm.digit_verts("thumb")))
    index = arm.head["index_01_l"] + (arm.head["index_01_l"] - wrist)
    end = fp.tip_end(arm, "thumb")

    def cost(angles):
        pose = arm.rest()
        arm.thumb(pose, angles)
        points = arm.points(pose, ids)
        out = 0.0
        for p in points.values():                           # the palm's plane: 15.6 mm under the heel, 10 mm under the knuckles
            plane = wrist.z - .0156 + .0056 * min(1.0, max(0.0, (p.x - wrist.x - .014) / .064))
            out += max(0.0, plane - p.z)
        return out * 100 + max(0.0, .085 - (points[end] - index).length) * 40

    bounds = [(-60, 60), (-45, 70), (-55, 55), (0, 25), (0, 25)]
    found = [fp.climb(cost, start, bounds, 600, .18, seed) for seed, start in enumerate(([0, 0, 0, 8, 8], [-30, -20, 20, 10, 10], [-20, 20, -30, 5, 5]))]
    best = min(found, key=lambda r: r[1])[0]
    print("FLAT THUMB", [round(a) for a in best], round(cost(best), 2))
    return best


def carry(fp, arm, device):
    """The left hand palm up under the device; returns (pose, cost, numbers)."""
    from mathutils import Vector
    gap, parts = under_gap(device), regions(arm)
    near = [i for i, v in enumerate(arm.skin.verts) if v.x > arm.head["lowerarm_l"].x + .02]

    flat_thumb = flatten_thumb(fp, arm)

    def place(q):
        yaw, back_of, aside, pitch, roll = q
        along = -(device.u * math.cos(math.radians(yaw)) + device.s * math.sin(math.radians(yaw)))
        side = along.cross(-device.n).normalized()
        along = fp.rot(side, pitch) @ along
        back = fp.rot(along, roll) @ (-device.n - along * (-device.n).dot(along)).normalized()
        turn = arm.hand_turn(along, back)
        flat = -along + device.n * along.dot(device.n)
        wrist = device.c + flat.normalized() * back_of + side * aside
        low, high = -.09, -.02
        hand = parts["heel"] + parts["thumb ball"] + parts["under the knuckles"]
        pose = arm.rest()
        arm.thumb(pose, flat_thumb)
        for _ in range(11):
            mid = (low + high) / 2
            arm.reach(wrist + device.n * mid, turn, pose)
            if min(map(gap, arm.points(pose, hand).values())) < fp.CONTACT:
                high = mid
            else:
                low = mid
        missing = arm.reach(wrist + device.n * low, turn, pose, lambda trial: max(0, abs(arm.angles(trial)[0]) - 30))
        return pose, missing

    def cost(q):
        pose, missing = place(q)
        points = arm.points(pose, near)
        bend, aside, _elbow = arm.angles(pose)
        touch = sum(max(0.0, min(gap(points[i]) for i in parts[k] if i in points)) for k in ("heel", "under the knuckles") if any(i in points for i in parts[k]))
        sunk = sum(max(0.0, -gap(p) - .0008) for p in points.values())
        arm.finger(pose, "middle", (12, 6, 5))                  # the fingers nearly straight: their tips are to reach the underside so
        reach = abs(min(map(gap, arm.points(pose, arm.verts_of("middle3")).values())) - fp.CONTACT)
        knuckle = arm.chain(pose)["middle_01_l"][1] - device.c
        off = (knuckle - device.n * knuckle.dot(device.n)).length
        return (missing * 5000 + max(0, abs(bend) - 50) * .5 + abs(bend) * .02 + max(0, abs(aside) - 28) * .3 + touch * 2000
                + reach * 600 + sunk * 800 + max(0.0, off - .035) * 300)

    limits = [(5, 75), (.02, .09), (-.025, .025), (-30, 14), (-14, 14)]
    starts = ([35, .048, 0, -8, 0], [55, .055, .005, -14, 5], [20, .045, -.005, -4, -5])
    best, value = min((fp.climb(cost, start, limits, 300, .15, seed) for seed, start in enumerate(starts)), key=lambda r: r[1])
    pose, missing = place(best)
    # the fingers: the root joint turns toward the disk until the finger touches it
    flex = {}
    for digit, spread in zip(("index", "middle", "ring"), (-8, 0, 8)):
        ids = arm.digit_verts(digit)
        low, high = -30.0, 45.0
        for _ in range(12):
            mid = (low + high) / 2
            arm.finger(pose, digit, (mid, 6, 5), spread)
            if min(map(gap, arm.points(pose, ids).values())) < fp.CONTACT:
                high = mid
            else:
                low = mid
        arm.finger(pose, digit, (low, 6, 5), spread)
        flex[digit] = round(low)
    thumb = arm.digit_verts("thumb")
    ball, pad = arm.verts_of("thumb1"), arm.verts_of("thumb3")
    index = arm.points(pose, [fp.tip_end(arm, "index")])[fp.tip_end(arm, "index")]

    def thumb_cost(angles):
        arm.thumb(pose, angles)
        points = arm.points(pose, thumb + [fp.tip_end(arm, "thumb")])
        sunk = sum(max(0.0, -gap(p) - .0008) for p in arm.points(pose, thumb + parts["thumb ball"]).values())
        spread = (points[fp.tip_end(arm, "thumb")] - index).length
        return (abs(min(gap(points[i]) for i in pad) - fp.CONTACT) * 800 + abs(min(gap(points[i]) for i in ball) - fp.CONTACT) * 300
                + sunk * 800 + max(0.0, .085 - spread) * 40 + (angles[3] + angles[4]) * .002)

    bounds = [(-60, 60), (-45, 70), (-55, 55), (0, 25), (0, 25)]
    found = [fp.climb(thumb_cost, start, bounds, 700, .18, seed) for seed, start in enumerate(([0, 0, 0, 8, 8], [-20, -20, 20, 10, 10], [25, -10, -25, 5, 5]))]
    arm.thumb(pose, min(found, key=lambda r: r[1])[0])
    points = arm.points(pose)
    contacts = {k: round(min(gap(points[i]) for i in ids) * 1000, 2) for k, ids in parts.items()}
    contacts |= {f"{d} tip": round(min(gap(points[i]) for i in arm.verts_of(f"{d}3")) * 1000, 2) for d in ("thumb", "index", "middle", "ring")}
    bend, aside, elbow = arm.angles(pose)
    knuckle = arm.chain(pose)["middle_01_l"][1] - device.c
    numbers = {"wrist bend": round(bend), "wrist aside": round(aside), "elbow": round(elbow), "out of reach mm": round(missing * 1000, 1),
               "middle root from center mm": round((knuckle - device.n * knuckle.dot(device.n)).length * 1000),
               "yaw": round(best[0]), "finger root flex": flex, "contacts mm": contacts,
               "deepest mm": round(min(map(gap, fp.surface(arm, points))) * 1000, 2)}
    return pose, value, numbers


def under(path):
    """Solve the carried pose at each tilt, keep the one with the least wrist bend that fits, tap the map and take the pictures."""
    import bpy
    from mathutils import Vector
    import fp_hand_cage_views as views
    studio = views.CageStudio()
    fp = studio.fp
    fp.tapper = tapper
    arm = studio.arms["l"]

    def load(tilt):
        for obj in studio.stand:
            bpy.data.objects.remove(obj)
        studio.stand = []
        return hold.Device(path, studio, tilt=tilt)

    tried = []
    for tilt in TILTS:
        pose, value, numbers = carry(fp, arm, load(tilt))
        print("UNDER tilt", tilt, round(value, 2), numbers, flush=True)
        worst = max(max(0.0, v) for v in numbers["contacts mm"].values())
        tried.append((abs(numbers["wrist bend"]) + worst * 3 - min(0, numbers["deepest mm"] + 1) * 10, tilt, pose, numbers))
    _score, tilt, left, numbers = min(tried, key=lambda t: t[0])
    print("UNDER chosen tilt", tilt, numbers)
    device = load(tilt)
    base_pose, tip = tapper(studio.arms["r"])
    others = list(arm.points(left).values())
    taps = {}
    for name, target in {"center": (0, 0), "map far edge": (-.096, 0)}.items():
        pose, missing, gap = fp.tap(studio.arms["r"], base_pose, tip, device, target, others)
        print(f"TAP {name}: missing {missing:.1f} mm, fingertip gap {gap:.2f} mm")
        taps[name] = pose
    right = taps["center"]
    print(f"UNDER map covered from the eyes: carrying hand {hold.covered(device, Vector(), arm, arm.points(left)):.1f} %, "
          f"tapping hand {hold.covered(device, Vector(), studio.arms['r'], studio.arms['r'].points(right)):.1f} %")
    UNDER.write_text(json.dumps({"tilt": tilt, "l": fp.packed(left), "r": fp.packed(right)}), encoding="utf-8")
    studio.pose("l", left)
    studio.pose("r", right)
    studio.side_light(1)
    z, camera = Vector((0, 0, 1)), studio.camera.data
    for view in ("eyes", "front", "below"):
        studio.objects["r"].hide_render = view == "below"
        camera.clip_start, camera.clip_end, camera.sensor_width, camera.sensor_fit = .01, 20, 36, "AUTO"
        camera.lens = 18 / math.tan(math.radians({"eyes": 55, "front": 42, "below": 40}[view]) / 2)
        eye = {"eyes": Vector(), "front": device.at(-.42, 0, .12), "below": device.at(.08, .24, -.28)}[view]
        studio.aim(eye, device.c, z)
        studio.render(f"cage_under_{view}")


def under_sheet():
    from PIL import Image, ImageDraw
    labels = {"cage_under_eyes": "under: from the eyes", "cage_under_front": "under: from the front",
              "cage_under_below": "under: from below and the side", "cage_scanner_eyes": "rim hold (before): from the eyes"}
    whole = Image.new("RGB", (2 * SIZE, 2 * (SIZE + 30)), "white")
    pen = ImageDraw.Draw(whole)
    for n, (name, label) in enumerate(labels.items()):
        x, y = n % 2 * SIZE, n // 2 * (SIZE + 30)
        whole.paste(Image.open(OUT / f"{name}.png"), (x, y + 30))
        pen.text((x + 10, y + 8), label, fill="black", font_size=18)
    whole.save(OUT / "new_scanner_under.png")
    print("SHEET", OUT / "new_scanner_under.png")


def main(argv):
    if "--under-sheet" in argv:
        under_sheet()
        return
    if "--under" in argv:
        under(Path(argv[argv.index("--device") + 1]).resolve())
        return
    if "--sheet" in argv:
        sheet()
        return
    import fp_hand_cage_views as views
    rim = float(argv[argv.index("--rim") + 1]) if "--rim" in argv else hold.RIM_THICK
    studio = views.CageStudio()
    fp = studio.fp
    fp.tapper = tapper
    device = hold.Device(Path(argv[argv.index("--device") + 1]).resolve(), studio)
    if "--render-only" in argv:
        data = json.loads(SAVED.read_text(encoding="utf-8"))
        left, right = fp.unpacked(data["l"]), fp.unpacked(data["r"])
    else:
        hold.TAPS = {"center": (0, 0)}
        left, right = hold.solve(fp, device, studio.arms, rim)
        SAVED.write_text(json.dumps({"l": fp.packed(left), "r": fp.packed(right)}), encoding="utf-8")
    shoot(studio, device, left, right)


if __name__ == "__main__":
    main(sys.argv[1:])
