"""The Earth by day and by night, and the Moon, for seeing large: out of a mothership's window and in a game's menu.

Run in Blender:  import runpy; runpy.run_path(r"<repo>/art/scripts/planets.py", run_name="__main__")
Exports Assets/Art/Global/Space/SP_Earth_Night_01.fbx, SP_Earth_Day_01.fbx and SP_Moon_01.fbx.

These hang in space: the origin is at the centre (not on the floor), north is +Z and longitude 0 faces -Y. The Earth's land surface is 1 m from the centre
and the Moon's 0.27 m, so a game can scale both by one number. The weather is a layer of its own: three sets of cloud bands (`Clouds`, `Clouds_B`,
`Clouds_C`, one shown at a time) that turn about the poles, and four storms (`Storm_N_01` to `_03`, `Storm_S_01`), each with its origin in its middle and
its Z pointing outward. By night, `CityLights` is a mesh of its own, shown or hidden as an option.

Parts:  body   sea at 0.9965 m and land at 1.000 m (mountains a little higher), joined by low walls along every coast, so the surface is closed
        Clouds, Clouds_B, Clouds_C  soft closed patches, thin at the rim, 1.012 to 1.022 m out, over the body, not touching it
        Storm_*  an eye and two arms, 1.022 to 1.029 m out, over the bands
        CityLights  small three-sided pyramids sunk into the land where the large cities are
"""

import importlib
import random
import sys
from math import cos, radians, sin
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))

import bmesh
from mathutils import Matrix, Vector
from mathutils.geometry import intersect_ray_tri

import common
import props_lib
import planet_coasts as coasts
import planet_mesh as mesh
import planet_places as places
for _m in (common, props_lib, coasts, mesh, places):
    importlib.reload(_m)

SEA, LAND, PEAK = 0.9965, 1.0, 0.002       # a low step: seen close from orbit a higher one stands up like a slab
OCEAN_POLE = mesh.direction(-30, -138)
MOON = 0.27
STORM = 1.024                  # the storms' height, above every band, so that nothing cuts when the bands turn beneath
MOON_POLE = mesh.direction(-5, 100)
WHITE = "porcelain"
DAY = {"sea": "book_blue", "shelf": "truck_blue", "land": "grass", "coast": "dough", "ice": "enamel_white", "icewall": "egg_blue",
       "tundra": "mould"}
NIGHT_SEA, NIGHT_LAND, NIGHT_DRY, NIGHT_ICE, NIGHT_COAST = "navy", "roof_green", "alien_dark", "grey_cat", "alien_dark"
NIGHT_CLOUD = "fabric_blue"
NIGHT_ICE_WALL = "siding_grey"
HIGHLAND = "hair_grey"
ICE_RINGS = (coasts.GREENLAND, coasts.ANTARCTICA, coasts.PACK_ICE)
COLD_RINGS = (coasts.ELLESMERE, coasts.SVALBARD, coasts.VICTORIA)


def _rings_of(outlines, step):
    """Closed outlines of directions cut to about step degrees."""
    return [[q for a, b in zip(pts, pts[1:] + pts[:1]) for q in mesh.slerp_points(a, b, step)] for pts in outlines]


def _rings(outlines, step):
    return _rings_of([[mesh.direction(*p) for p in ring] for ring in outlines], step)


def _held(lat, lon, at):
    """True when the ellipse (lat, lon, half height, half width) holds the place."""
    elat, elon, h, w = at
    return ((lat - elat) / h) ** 2 + (((lon - elon + 180) % 360 - 180) / w) ** 2 <= 1


def climate(c, ring):
    """The day colour of the land at direction c, which lies in outline number ring."""
    lat, lon = mesh.lat_lon(c)
    if coasts.LAND[ring] in ICE_RINGS:
        return DAY["ice"]
    if coasts.LAND[ring] in COLD_RINGS or lat > 68:
        return DAY["tundra"]
    for colour, *at in places.BIOMES:
        if _held(lat, lon, at):
            # the high plateaus of Asia are broken up: two faces in five are dry ground
            broken = colour == places.ROCK and lon > 60 and int(abs(lat * 7 + lon * 3)) % 5 < 2
            return places.DRY if broken else colour
    return places.BOREAL if lat > 50 else DAY["land"]


def earth_shape():
    """The body's triangulation and, for each triangle, the number of the land outline it lies in (None: sea)."""
    outlines = coasts.LAND + coasts.WATER
    sphere = mesh.Sphere(_rings(outlines, 9.0), mesh.icosphere(4), OCEAN_POLE, clear=2.6)
    n = len(coasts.LAND)
    where = []
    for t in sphere.triangles:
        hit = next((k for k in range(n) if sphere.inside(sphere.rings[k], t)), None)
        if any(sphere.inside(r, t) for r in sphere.rings[n:]):
            hit = None
        where.append(hit)
    land = mesh.unpinch(sphere, [w is not None for w in where])
    for i, t in enumerate(sphere.triangles):
        if land[i] and where[i] is None:                       # filled to part a pinch: take the neighbour's outline
            where[i] = next(where[j] for j, u in enumerate(sphere.triangles) if where[j] is not None and set(t) & set(u))
    return sphere, [w if h else None for w, h in zip(where, land)]


def _heights(sphere, where):
    """The radius of each point where it belongs to land: mountains stand a little higher, never at a coast."""
    shore = {v for t, w in zip(sphere.triangles, where) if w is None for v in t}
    high = []
    for i, p in enumerate(sphere.points):
        lat, lon = mesh.lat_lon(p)
        rock = i not in shore and any(c == places.ROCK and _held(lat, lon, at) for c, *at in places.BIOMES)
        high.append(LAND + PEAK if rock else LAND)
    return high


def _face(p, colour, pts):
    """One triangle, facing the way its winding says."""
    a, b, c = pts[:3]
    p.poly(colour, pts, facing=(b - a).cross(c - a))


def _sea_colour(t, shore, night):
    if night:
        return NIGHT_SEA
    return DAY["shelf"] if shore & set(t) else DAY["sea"]


def _land_colour(c, ring, night):
    colour = climate(c, ring)
    if not night:
        return colour
    if colour == DAY["ice"]:
        return NIGHT_ICE
    return NIGHT_DRY if colour in (places.DESERT, places.DRY, places.ROCK) else NIGHT_LAND


def _wall_colour(c, ring, night):
    icy = climate(c, ring) == DAY["ice"]
    if night:
        return NIGHT_ICE_WALL if icy else NIGHT_COAST
    return DAY["icewall"] if icy else DAY["coast"]


def body(p, sphere, where, night):
    high = _heights(sphere, where)
    land = [w is not None for w in where]
    shore = {v for t, h in zip(sphere.triangles, land) if h for v in t}
    ring_at = {}
    for t, w in zip(sphere.triangles, where):
        for a, b in zip(t, t[1:] + t[:1]):
            ring_at[(a, b)] = w
        c = sphere.centre(t)
        if w is None:
            _face(p, _sea_colour(t, shore, night), [sphere.points[i] * SEA for i in t])
        else:
            _face(p, _land_colour(c, w, night), [sphere.points[i] * high[i] for i in t])
    for a, b in mesh.rim_edges(sphere, land):
        pa, pb = sphere.points[a], sphere.points[b]
        colour = _wall_colour((pa + pb).normalized(), ring_at[(a, b)], night)
        _face(p, colour, [pa * high[a], pa * SEA, pb * SEA])
        _face(p, colour, [pa * high[a], pb * SEA, pb * high[b]])
    return high


def _stations(spine, step=7.0):
    """The spine cut to about step degrees: (direction, half width in degrees) for each station."""
    out = []
    for (la, lo, w), (la2, lo2, w2) in zip(spine, spine[1:]):
        a, b = mesh.direction(la, lo), mesh.direction(la2, lo2)
        pts = mesh.slerp_points(a, b, step)
        out += [(q, w + (w2 - w) * i / len(pts)) for i, q in enumerate(pts)]
    la, lo, w = spine[-1]
    return out + [(mesh.direction(la, lo), w)]


def _closed(p, colour, faces):
    """Add a closed shell round the outside of the globe whose faces are all wound the same way, turning them outward."""
    flip = sum(a.dot(b.cross(c)) for a, b, c in faces) < 0
    for a, b, c in faces:
        _face(p, colour, [a, c, b] if flip else [a, b, c])


def _beyond(end, before, far):
    """The direction far degrees past end, going on from before."""
    ahead = (end - before * end.dot(before)).normalized()
    return (end * cos(radians(far)) + ahead * sin(radians(far))).normalized()


def cloud(p, colour, stations, edge, seed):
    """A soft closed patch along the stations: thin at its rim, thickest along the middle, its ends rounded off."""
    shaped = []
    for i, (d, w) in enumerate(stations):
        ahead = stations[min(i + 1, len(stations) - 1)][0] - stations[max(i - 1, 0)][0]
        shaped.append((d, min(4.8, w * (1 + 0.18 * sin(i * 2.3 + seed))), d.cross(ahead).normalized()))
    (first, w0, s0), (last, w1, s1) = shaped[0], shaped[-1]
    shaped.insert(0, (_beyond(first, shaped[1][0], w0 * 0.65), w0 * 0.68, s0))
    shaped.append((_beyond(last, shaped[-2][0], w1 * 0.65), w1 * 0.68, s1))
    rows = []
    for i, (d, w, side) in enumerate(shaped):
        half = sin(radians(w))
        lean = 1 + 0.2 * sin(i * 3.7 + seed)
        rows.append([(d + side * half * lean).normalized() * edge, d * (edge + 0.0012 * min(w, 4.5)),
                     (d - side * half * (2 - lean)).normalized() * edge])
    start = _beyond(shaped[0][0], shaped[1][0], shaped[0][1]) * edge
    stop = _beyond(shaped[-1][0], shaped[-2][0], shaped[-1][1]) * edge
    faces = []
    for a, b in zip(rows, rows[1:]):
        for k in range(3):
            faces += [(a[k], a[(k + 1) % 3], b[(k + 1) % 3]), (a[k], b[(k + 1) % 3], b[k])]
    for k in range(3):
        faces += [(start, rows[0][(k + 1) % 3], rows[0][k]), (stop, rows[-1][k], rows[-1][(k + 1) % 3])]
    _closed(p, colour, faces)


def eye(p, colour, centre, radius, edge):
    """The middle of a cyclone: a closed round cap with a small dimple for its eye."""
    d = mesh.direction(*centre)
    rim = _crater(centre[0], centre[1], radius, 1.0, 8)
    inner = _crater(centre[0], centre[1], radius, 0.42, 8)
    rim, inner = [q.normalized() * edge for q in rim], [q.normalized() * (edge + 0.0085) for q in inner]
    top, bottom = d * (edge + 0.004), d * (edge - 0.001)
    faces = []
    for k in range(8):
        j = (k + 1) % 8
        faces += [(rim[k], rim[j], inner[j]), (rim[k], inner[j], inner[k]), (inner[k], inner[j], top), (rim[j], rim[k], bottom)]
    _closed(p, colour, faces)


def clouds(p, colour):
    """The weather as parts: three sets of bands that turn about the poles, and each storm above them on an axis of its own."""
    for role, _, bands in places.CLOUD_SETS:
        with p.part(role, pivot=(0, 0, 0), kind="spin", axis="z", limit=360):
            for k, spine in enumerate(bands):
                cloud(p, colour, _stations(spine), 1.0146 + 0.0007 * (k % 3), k)
    for k, (role, (lat, lon, radius, turn)) in enumerate(zip(places.STORMS, places.CYCLONES)):
        # about the part's own outward axis: anticlockwise seen from above in the north, clockwise in the south
        axis = (0, 0, 1) if lat > 0 else (0, 0, -1)
        with p.part(role, pivot=mesh.direction(lat, lon) * STORM, kind="spin", axis=axis, limit=360):
            eye(p, colour, (lat, lon), radius * 0.25, STORM + 0.0006)
            for arm, spine in enumerate(places.cyclone((lat, lon), radius, turn)):
                cloud(p, colour, [(mesh.direction(la, lo), w) for la, lo, w in spine], STORM + 0.0005 * arm, k)


def _option(obj, group, choice, default, order, none):
    obj["option_group"], obj["option"], obj["option_default"], obj["option_order"], obj["option_none"] = group, choice, default, order, none
    obj["moving"] = True                                      # an option that is also a moving part


def weather(coll):
    """Mark the cloud sets and storms as options, and turn each storm's frame so that its Z points away from the globe."""
    named = {common.plain(o.name): o for o in coll.all_objects}
    for order, (role, choice, _) in enumerate(places.CLOUD_SETS):
        _option(named[role], "Clouds", choice, order == 0, order, "None")
    for order, (role, (lat, lon, *_)) in enumerate(zip(places.STORMS, places.CYCLONES)):
        obj = named[role]
        out = mesh.direction(lat, lon)
        east = Vector((0, 0, 1)).cross(out).normalized()
        frame = Matrix((east, out.cross(east), out)).transposed()
        obj.data.transform(frame.inverted().to_4x4())
        obj.rotation_euler = frame.to_euler()
        _option(obj, "Storms", "On", True, len(places.CLOUD_SETS) + order, "Off")


def _surface(land_faces, d):
    """The point of the land surface under direction d, or None at sea."""
    for a, b, c in land_faces:
        hit = intersect_ray_tri(a, b, c, d, Vector((0, 0, 0)), True)
        if hit is not None and hit.dot(d) > 0:
            return hit
    return None


def _scatter(faces, city, spots, rng):
    """Add the lights of one city (lat, lon, count, spread) to spots: a great urban area has a large one with small ones close round it."""
    lat, lon, count, spread = city
    great = (lat, lon) in places.GREAT
    wanted = min(count, 4) if great else 1 + (count >= 5)
    reach = max(spread, 1.6 if great else 1.0)          # how far round the city its lights lie, in degrees
    placed = 0
    for attempt in range(wanted * 8):
        if placed == wanted:
            return
        off = 0 if attempt == 0 else reach * rng.uniform(0.8, 1.5)
        # seeded modelling variation, not security
        a = rng.uniform(0, 6.283)  # NOSONAR
        at = _surface(faces, mesh.direction(lat + off * sin(a), lon + off * cos(a) / max(0.3, cos(radians(lat)))))
        size = 0.026 if great and placed == 0 else 0.0105
        if at is not None and all((at - q).length >= size + other + 0.001 for q, other in spots):
            spots.append((at, size))
            placed += 1


def light_places(sphere, where, high):
    """Where the lights stand: points on the land, the great areas first, then the other cities (one in four of the small towns)."""
    faces = [[sphere.points[i] * high[i] for i in t] for t, w in zip(sphere.triangles, where) if w is not None]
    rng = random.Random(1969)
    spots = []
    small = [c for c in places.CITIES if c[2] == 1]
    cities = sorted((c for c in places.CITIES if c[2] > 1), key=lambda c: (c[0], c[1]) not in places.GREAT)
    for city in cities + small[::4]:
        _scatter(faces, city, spots, rng)
    return spots


def lights_object(spots, coll, parent):
    """The city lights as one mesh under the body, shown or hidden as an option."""
    bm = bmesh.new()
    for at, size in spots:
        up = at.normalized()
        east = Vector((0, 0, 1)).cross(up).normalized()
        north = up.cross(east)
        base = [at - up * 0.003 + (east * cos(radians(a)) + north * sin(radians(a))) * size for a in (90, 210, 330)]
        tip = at + up * (0.004 + size * 0.4)
        v = [bm.verts.new(q) for q in base + [tip]]
        for f in ((0, 1, 3), (1, 2, 3), (2, 0, 3), (0, 2, 1)):
            bm.faces.new([v[i] for i in f])
    obj = common.new_mesh_object("CityLights", bm, coll, "glow_amber", flat=True)
    obj.parent = parent
    obj["option_group"] = "City lights"
    obj["option"] = "On"
    obj["option_default"] = True
    obj["option_order"] = 0
    obj["option_none"] = "Off"
    return obj


def earth(name, night):
    sphere, where = earth_shape()
    p = props_lib.Prop(name)
    high = body(p, sphere, where, night)
    clouds(p, NIGHT_CLOUD if night else WHITE)
    obj, coll = p.finish()
    weather(coll)
    if night:
        lights_object(light_places(sphere, where, high), coll, obj)
    return obj, coll


# ===== The Moon ======================================================================================================
def _crater(lat, lon, radius, scale, sides):
    d = mesh.direction(lat, lon)
    east = Vector((0, 0, 1)).cross(d).normalized()
    north = d.cross(east)
    r = radians(radius * scale)
    return [d * cos(r) + (east * cos(6.2832 * k / sides) + north * sin(6.2832 * k / sides)) * sin(r) for k in range(sides)]


def _ray(bearing, longest, taken):
    """One of Tycho's rays as a thin outline, as long as it can be without coming near an outline already there (None: no room)."""
    lat, lon, radius = places.TYCHO
    d = mesh.direction(lat, lon)
    east = Vector((0, 0, 1)).cross(d).normalized()
    north = d.cross(east)
    way = north * cos(radians(bearing)) + east * sin(radians(bearing))
    side = d.cross(way).normalized()

    def at(far, across):
        q = d * cos(radians(far)) + way * sin(radians(far))
        return (q + side * sin(radians(across))).normalized()

    foot = radius * 1.45 + 2.0
    reach = foot
    while reach < longest and all(mesh.segment_gap(at(reach + 2, 0), a, b) > 3.0 for a, b in taken):
        reach += 2
    if reach < foot + 8:
        return None
    return [at(foot, 1.9), at(reach, 0), at(foot, -1.9)]


def _sides(radius):
    """A crater's corners: more for a bigger one."""
    if radius > 9:
        return 10
    if radius > 4:
        return 8
    return 6


def _key(q):
    return tuple(round(x, 5) for x in q)


def _craters(rings):
    """Add each crater's three rings (rim foot, rim, floor) to rings; returns the radius of their points and the floors' middles."""
    radius_of, floors = {}, []
    for lat, lon, r in places.CRATERS:
        sides = _sides(r)
        for scale, height in ((1.45, 0.0), (1.0, 0.0012 + 0.0005 * r), (0.66, -0.0022)):
            ring = _crater(lat, lon, r, scale, sides)
            radius_of.update({_key(q.normalized()): MOON + height for q in ring})
            rings.append(ring)
        middle = mesh.direction(lat, lon)
        radius_of[_key(middle)] = MOON + (0.001 if r > 7 else -0.003)
        floors.append(middle)
    return radius_of, floors


def _add_rays(rings):
    for bearing, longest in places.RAYS:
        taken = [(a, b) for ring in rings for a, b in zip(ring, ring[1:] + ring[:1])]
        ray = _ray(bearing, longest, taken)
        if ray:
            rings += _rings_of([ray], 9.0)


def _moon_colour(sphere, t, seas, craters_end):
    """The colour of one triangle of the Moon: a crater over a sea over a ray over the highland."""
    colour = HIGHLAND
    if any(sphere.inside(ring, t) for ring in sphere.rings[craters_end:]):
        colour = WHITE
    if any(sphere.inside(sphere.rings[k], t) for k in range(seas)):
        colour = "fur_grey"
    for n, crater in enumerate(places.CRATERS):
        rim, floor = (sphere.rings[seas + 3 * n + k] for k in (1, 2))
        if sphere.inside(floor, t):
            colour = "rock"
        elif sphere.inside(rim, t):
            colour = "office_grey"
            if crater == places.TYCHO:
                colour = WHITE
    return colour


def moon_shape():
    """The Moon's triangulation, its triangles' colours and its points' radii."""
    rings = _rings(places.MARIA, 9.0)
    seas = len(rings)
    radius_of, floors = _craters(rings)
    craters_end = len(rings)
    _add_rays(rings)
    fill = floors + mesh.icosphere(6)
    sphere = mesh.Sphere(rings, fill, MOON_POLE, clear=2.0)
    radii = [radius_of.get(_key(q), MOON) for q in sphere.points]
    colours = [_moon_colour(sphere, t, seas, craters_end) for t in sphere.triangles]
    return sphere, colours, radii


def moon(name="SP_Moon_01"):
    sphere, colours, radii = moon_shape()
    p = props_lib.Prop(name)
    for t, colour in zip(sphere.triangles, colours):
        _face(p, colour, [sphere.points[i] * radii[i] for i in t])
    return p.finish()


def run():
    for build, name in ((lambda n: earth(n, True), "SP_Earth_Night_01"), (lambda n: earth(n, False), "SP_Earth_Day_01"), (moon, "SP_Moon_01")):
        obj, coll = build(name)
        print(common.stats(obj))
        # the game switches the weather itself, so the file carries every set and storm as a mesh of its own
        common.export_fbx(coll, f"Assets/Art/Global/Space/{name}.fbx", sockets=False, every_choice=True)
    props_lib.write_interactions()
    print("planets done")


if __name__ == "__main__":
    run()
