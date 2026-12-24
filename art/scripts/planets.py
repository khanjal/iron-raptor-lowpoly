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
        CityLights  small flat hexagons lying on the land, clustered on the large cities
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
from mathutils.geometry import intersect_line_line_2d, intersect_ray_tri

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
    """The wall round a cyclone's eye: a closed ring, so that the ground shows through the middle."""
    inner, crest, outer = (_crater(centre[0], centre[1], radius, k, 8) for k in (0.55, 0.95, 1.4))
    inner, outer = [q.normalized() * edge for q in inner], [q.normalized() * edge for q in outer]
    crest = [q.normalized() * (edge + 0.0016) for q in crest]
    faces = []
    for k in range(8):
        j = (k + 1) % 8
        for a, b in ((inner, crest), (crest, outer), (outer, inner)):
            faces += [(a[k], b[k], b[j]), (a[k], b[j], a[j])]
    _closed(p, colour, faces)


# the weather of each set: (fronts in each half of the globe, clusters round the equator, puffy fields, patches with a hole, flecks)
WEATHER = {"Clouds": (2, 2, 5, 3, 10), "Clouds_B": (1, 3, 2, 2, 6), "Clouds_C": (3, 6, 6, 3, 24)}


def _near(at, rng, spread):
    """A direction about spread degrees from at."""
    shake = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1)))
    return (at + shake * radians(spread) * 0.7).normalized()


def _flat(points, at):
    """Directions as seen from the globe's center on the plane touching it at `at`: great circles come out as straight lines."""
    east = Vector((0, 0, 1)).cross(at).normalized()
    north = at.cross(east)
    return [Vector((q.dot(east) / q.dot(at), q.dot(north) / q.dot(at))) for q in points]


def _within(point, ring):
    hit = False
    for a, b in zip(ring, ring[1:] + ring[:1]):
        if (a.y > point.y) != (b.y > point.y) and point.x < a.x + (point.y - a.y) * (b.x - a.x) / (b.y - a.y):
            hit = not hit
    return hit


def _overlap(one, other):
    """True when two flat outlines cross or one lies inside the other."""
    if _within(one[0], other) or _within(other[0], one):
        return True
    return any(intersect_line_line_2d(a, b, c, d) is not None
               for a, b in zip(one, one[1:] + one[:1]) for c, d in zip(other, other[1:] + other[:1]))


def _clear(middle, rim, made):
    """True when a patch with this outline touches none of those already made (none reaches 12 degrees from its middle)."""
    grown = _flat([(middle + (q - middle) * 1.04).normalized() for q in rim], middle)
    return not any(mesh.angle(middle, other) < 24 and _overlap(grown, _flat(theirs, middle)) for other, _, _, theirs in made)


def _join(made, middle, radius, kind, rng):
    """Add a patch (middle, radius in degrees, kind, outline); one that would cut into another is moved off it, or left out."""
    for attempt in range(14):
        at = _near(middle, rng, radius * 0.35 * attempt) if attempt else middle
        size = radius * (1 - 0.02 * attempt)
        rim = _rim(at, size, kind, rng)
        if _clear(at, rim, made):
            made.append((at, size, kind, rim))
            return


def _front(made, lat, lon, rng):
    """A long curved front: pieces along an arc that sweeps toward the pole and eastward."""
    north = 1 if lat > 0 else -1
    for k in range(9):
        t = k / 8
        d = mesh.direction(lat + north * 24 * t * t, lon + 46 * t)
        _join(made, _near(d, rng, 1.6), rng.uniform(4.5, 7.5) * (1 - 0.4 * t), "tail" if k % 3 == 0 else "patch", rng)


def _holes(made, count, rng):
    for k in range(count):
        lat = rng.uniform(8, 45) * (1 if k % 2 else -1)
        _join(made, mesh.direction(lat, rng.uniform(-180, 180)), rng.uniform(5.0, 7.5), "hole", rng)


def _fronts(made, count, rng):
    for half in (1, -1):
        for k in range(count):
            _front(made, half * rng.uniform(29, 36), -180 + 360 * (k + rng.uniform(0.0, 0.6)) / count + (0 if half > 0 else 70), rng)


def _clusters(made, count, rng):
    """The broken band round the equator."""
    for k in range(count):
        at = mesh.direction(rng.uniform(-4, 10), -180 + 360 * (k + rng.uniform(0.1, 0.8)) / count)
        for _ in range(5):
            _join(made, _near(at, rng, 8.0), rng.uniform(2.5, 7.0), "patch", rng)


def _fields(made, count, rng):
    for k in range(count):
        at = mesh.direction(rng.uniform(14, 30) * (1 if k % 2 else -1), -180 + 360 * (k + rng.uniform(0.2, 0.9)) / count)
        for _ in range(7):
            _join(made, _near(at, rng, 9.0), rng.uniform(2.0, 3.8), "puff", rng)


def _flecks(made, count, rng):
    big = [patch for patch in made if patch[1] > 3.5]
    target = len(made) + count
    for k in range(3000):
        if len(made) == target:
            return
        middle, radius = big[k % len(big)][:2]
        _join(made, _near(middle, rng, radius * 1.5), rng.uniform(0.7, 1.3), "fleck", rng)


def weather_patches(role):
    """The cloud of one set as (middle, radius, kind, outline): a broken band at the equator, curved fronts and puffy fields."""
    rng = random.Random(f"weather {role}")           # seeded modelling variation, not security  # NOSONAR
    made = []
    for lay, count in zip((_holes, _fronts, _clusters, _fields, _flecks), (WEATHER[role][i] for i in (3, 0, 1, 2, 4))):
        lay(made, count, rng)
    return made


POINTS = {"patch": (9, 12), "tail": (9, 12), "puff": (8, 9), "fleck": (4, 4), "hole": (9, 9)}


def _rim(middle, radius, kind, rng):
    """The ragged edge of a patch: uneven corners round its middle with bays between them, and for a front piece a tail to the west."""
    east = Vector((0, 0, 1)).cross(middle).normalized()
    north = middle.cross(east)
    n = rng.randint(*POINTS[kind])
    corners = []
    for k in range(n):
        bay = 0.68 if k % 4 == 1 else 1.0
        corners.append([6.2832 * (k + rng.uniform(-0.3, 0.3)) / n, radius * bay * rng.uniform(0.82, 1.15)])
    if kind == "tail":
        for corner in corners:
            off = abs(corner[0] - 3.6)                 # the corner that points a little south of west is drawn out
            if off < 3.1416 / n * 1.3:
                corner[1] = radius * 1.8
    return [(middle + (east * cos(a) * 1.15 + north * sin(a) * 0.85) * radians(min(r, 8.0))).normalized() for a, r in corners]        # longer faces would sag to the ground


def patch_shell(p, colour, patch, level):
    """A thin closed ragged patch; one with a hole is a ring."""
    middle, _, kind, outline = patch
    edge = 1.0146 + 0.0007 * level
    rim = [q * edge for q in outline]
    faces = []
    if kind == "hole":
        inner = [(middle * 1.6 + q.normalized()).normalized() for q in rim]
        crest = [((q.normalized() + d).normalized()) * (edge + 0.0015) for q, d in zip(rim, inner)]
        inner = [q * edge for q in inner]
        for k in range(len(rim)):
            j = (k + 1) % len(rim)
            for a, b in ((inner, rim), (rim, crest), (crest, inner)):
                faces += [(a[k], b[k], b[j]), (a[k], b[j], a[j])]
        _closed(p, colour, faces)
        return
    top, bottom = middle * (edge + 0.0015), middle * (edge - 0.0005)
    for a, b in zip(rim, rim[1:] + rim[:1]):
        faces += [(a, b, top), (b, a, bottom)]
    _closed(p, colour, faces)


def clouds(p, colour):
    """The weather as parts: three sets of bands that turn about the poles, and each storm above them on an axis of its own."""
    for role, _ in places.CLOUD_SETS:
        with p.part(role, pivot=(0, 0, 0), kind="spin", axis="z", limit=360):
            for k, patch in enumerate(weather_patches(role)):
                patch_shell(p, colour, patch, k % 3)
    for k, (role, (lat, lon, radius, turn)) in enumerate(zip(places.STORMS, places.CYCLONES)):
        # about the part's own outward axis: anticlockwise seen from above in the north, clockwise in the south
        axis = (0, 0, 1) if lat > 0 else (0, 0, -1)
        with p.part(role, pivot=mesh.direction(lat, lon) * STORM, kind="spin", axis=axis, limit=360):
            eye(p, colour, (lat, lon), radius * 0.25, STORM + 0.0011)
            for arm, spine in enumerate(places.cyclone((lat, lon), radius, turn)):
                cloud(p, colour, [(mesh.direction(la, lo), w) for la, lo, w in spine], STORM + 0.0005 * arm, k)


def _option(obj, group, choice, default, order, none):
    obj["option_group"], obj["option"], obj["option_default"], obj["option_order"], obj["option_none"] = group, choice, default, order, none
    obj["moving"] = True                                      # an option that is also a moving part


def weather(coll):
    """Mark the cloud sets and storms as options, and turn each storm's frame so that its Z points away from the globe."""
    named = {common.plain(o.name): o for o in coll.all_objects}
    for order, (role, choice) in enumerate(places.CLOUD_SETS):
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
    """The point of the land surface under direction d and that face's outward normal, or None at sea."""
    for a, b, c in land_faces:
        hit = intersect_ray_tri(a, b, c, d, Vector((0, 0, 0)), True)
        if hit is not None and hit.dot(d) > 0:
            normal = (b - a).cross(c - a).normalized()
            return hit, normal if normal.dot(a) > 0 else -normal
    return None


def _dot(faces, d, size):
    """The six corners of a light lying on the land at direction d, or None where it would hang over a coast or a fold of the ground."""
    found = _surface(faces, d)
    if found is None:
        return None
    at, up = found
    east = Vector((0, 0, 1)).cross(up).normalized()
    north = up.cross(east)
    corners = [at + (east * cos(radians(a)) + north * sin(radians(a))) * size for a in range(0, 360, 60)]
    for q in corners:
        below = _surface(faces, q.normalized())
        if below is None or abs((below[0] - q).dot(up)) > 0.0005:
            return None
    return [q + up * 0.0008 for q in corners]


def _place(faces, spots, lat, lon, size, reach, rng):
    """One more light within reach degrees of (lat, lon), not on another (they may all but touch); spots holds (middle, size, corners)."""
    for _ in range(30):
        far, way = abs(rng.gauss(0, reach)), rng.uniform(0, 6.283)
        d = mesh.direction(lat + far * sin(way), lon + far * cos(way) / max(0.3, cos(radians(lat))))
        if all((d - q.normalized()).length >= size + other + 0.0002 for q, other, _ in spots):
            corners = _dot(faces, d, size)
            if corners is not None:
                spots.append((sum(corners, Vector()) / 6, size, corners))
                return


LIGHTS = 480                    # flat dots of four triangles each
# strings of lights: the US east coast and Great Lakes, California, Brazil, the Nile, the Mediterranean, India, east China, Japan
STRINGS = (((44, -70), (41, -74), (39, -77), (35, -79), (30, -82), (26, -80)), ((43, -88), (42, -83), (44, -79), (46, -73)),
           ((39, -122), (36, -120), (34, -118), (32.5, -117)), ((-8, -35), (-13, -39), (-20, -41), (-23, -44), (-26, -49), (-31, -52)),
           ((31, 31), (29, 31), (26, 32.5), (24, 33)), ((37, -8), (40, -3), (43, 3), (44, 9), (41, 14), (39, 16.5)),
           ((23, 70), (19, 73), (13, 75), (10, 77), (13, 80), (18, 84), (22, 88)), ((39, 117), (35, 119), (31, 121), (26, 119), (23, 114)),
           ((34, 132), (35, 136), (36, 140), (39, 141)))


def _string(faces, spots, places_along, rng):
    """Lights every degree or so along a line of places."""
    for (la, lo), (la2, lo2) in zip(places_along, places_along[1:]):
        steps = max(1, int(mesh.angle(mesh.direction(la, lo), mesh.direction(la2, lo2)) / 1.1))
        for i in range(steps):
            _place(faces, spots, la + (la2 - la) * i / steps, lo + (lo2 - lo) * i / steps, rng.uniform(0.001, 0.0019), 0.35, rng)


def light_places(sphere, where, high):
    """Where the lights stand: a bright core on each great area, strings along the coasts, then the other cities, the larger first."""
    faces = [[sphere.points[i] * high[i] for i in t] for t, w in zip(sphere.triangles, where) if w is not None]
    rng = random.Random(1969)                         # seeded modelling variation, not security  # NOSONAR
    spots = []
    for lat, lon in places.GREAT:
        _place(faces, spots, lat, lon, 0.0035, 0.2, rng)
        for _ in range(6):
            _place(faces, spots, lat, lon, 0.0024, 0.25, rng)
        for k in range(8):
            _place(faces, spots, lat, lon, 0.0018 - 0.0001 * k, 0.8 + 0.3 * k, rng)
    for line in STRINGS:
        _string(faces, spots, line, rng)
    others = sorted((c for c in places.CITIES if (c[0], c[1]) not in places.GREAT), key=lambda c: -c[2])
    for spread_by in (0.3, 1.4, 2.6):
        for lat, lon, count, spread in others:
            if len(spots) >= LIGHTS:
                return spots
            _place(faces, spots, lat, lon, 0.001 + 0.0003 * min(count, 5) * (spread_by < 1), spread_by * spread, rng)
    return spots


def lights_object(spots, coll, parent):
    """The city lights as one mesh of flat hexagons under the body, shown or hidden as an option."""
    bm = bmesh.new()
    for middle, _, corners in spots:
        v = [bm.verts.new(q) for q in corners]
        face = bm.faces.new(v)
        face.normal_update()
        if face.normal.dot(middle) < 0:
            face.normal_flip()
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
