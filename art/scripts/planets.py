"""The Earth by day and by night, and the Moon, for seeing large: out of a mothership's window and in a game's menu.

Run in Blender:  import runpy; runpy.run_path(r"<repo>/art/scripts/planets.py", run_name="__main__")
Exports Assets/Art/Global/Space/SP_Earth_Night_01.fbx, SP_Earth_Day_01.fbx and SP_Moon_01.fbx.

These hang in space: the origin is at the centre (not on the floor), north is +Z and longitude 0 faces -Y. The Earth's land surface is 1 m from the centre
and the Moon's 0.27 m, so a game can scale both by one number. Parts: `Clouds` (a shell of patches that turns about the poles by itself) and, by night,
`CityLights` (a mesh of its own, shown or hidden as an option).

Parts:  body   sea at 0.986 m and land at 1.000 m (mountains a little higher), joined by walls along every coast, so the surface is closed
        Clouds  closed patches with a ridged top, 1.022 to 1.048 m out, over the body, not touching it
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
from mathutils import Vector
from mathutils.geometry import intersect_ray_tri

import common
import props_lib
import planet_coasts as coasts
import planet_mesh as mesh
import planet_places as places
for _m in (common, props_lib, coasts, mesh, places):
    importlib.reload(_m)

SEA, LAND, PEAK = 0.986, 1.0, 0.008
OCEAN_POLE = mesh.direction(-30, -138)
MOON = 0.27
MOON_POLE = mesh.direction(-5, 100)
WHITE = "porcelain"
DAY = {"sea": "book_blue", "shelf": "truck_blue", "land": "grass", "coast": "tan_b", "ice": "enamel_white", "icewall": WHITE,
       "tundra": "mould"}
NIGHT_SEA, NIGHT_LAND, NIGHT_DRY, NIGHT_ICE, NIGHT_COAST = "navy", "roof_green", "alien_dark", "grey_cat", "alien_dark"
ICE_RINGS = (coasts.GREENLAND, coasts.ANTARCTICA)
COLD_RINGS = (coasts.ELLESMERE, coasts.SVALBARD, coasts.VICTORIA)


def _rings(outlines, step):
    out = []
    for ring in outlines:
        pts = [mesh.direction(*p) for p in ring]
        out.append([q for a, b in zip(pts, pts[1:] + pts[:1]) for q in mesh.slerp_points(a, b, step)])
    return out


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
            return colour
    return places.BOREAL if lat > 50 else DAY["land"]


def earth_shape():
    """The body's triangulation and, for each triangle, the number of the land outline it lies in (None: sea)."""
    outlines = coasts.LAND + coasts.WATER
    sphere = mesh.Sphere(_rings(outlines, 9.0), mesh.icosphere(5), OCEAN_POLE, clear=2.6)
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


def _sea_colour(c, t, shore, night):
    if abs(mesh.lat_lon(c)[0]) > 80:
        return NIGHT_ICE if night else DAY["ice"]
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
    if night:
        return NIGHT_COAST
    return DAY["icewall"] if climate(c, ring) == DAY["ice"] else DAY["coast"]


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
            _face(p, _sea_colour(c, t, shore, night), [sphere.points[i] * SEA for i in t])
        else:
            _face(p, _land_colour(c, w, night), [sphere.points[i] * high[i] for i in t])
    for a, b in mesh.rim_edges(sphere, land):
        pa, pb = sphere.points[a], sphere.points[b]
        colour = _wall_colour((pa + pb).normalized(), ring_at[(a, b)], night)
        _face(p, colour, [pa * high[a], pa * SEA, pb * SEA])
        _face(p, colour, [pa * high[a], pb * SEA, pb * high[b]])
    return high


def _stations(spine, step=8.0):
    """The spine cut to about step degrees: (direction, half width in degrees) for each station."""
    out = []
    for (la, lo, w), (la2, lo2, w2) in zip(spine, spine[1:]):
        a, b = mesh.direction(la, lo), mesh.direction(la2, lo2)
        pts = mesh.slerp_points(a, b, step)
        out += [(q, w + (w2 - w) * i / len(pts)) for i, q in enumerate(pts)]
    la, lo, w = spine[-1]
    return out + [(mesh.direction(la, lo), w)]


def cloud(p, stations, mid, seed):
    """A closed patch with a ridge along it along the stations, pointed at both ends."""
    rows = []
    for i, (d, w) in enumerate(stations[1:-1], start=1):
        ahead = stations[i + 1][0] - stations[i - 1][0]
        side = d.cross(ahead).normalized()
        lump = 1 + 0.38 * sin(i * 2.3 + seed) + 0.15 * sin(i * 5.1 + seed * 2)
        half = sin(radians(w * lump * 1.15))
        along = 1 + 0.3 * sin(i * 3.7 + seed)
        rows.append([(d + side * half * along).normalized() * mid, d * (mid + 0.014),
                     (d - side * half * (2 - along)).normalized() * mid])
    first, last = stations[0][0] * mid, stations[-1][0] * mid
    faces = []
    for a, b in zip(rows, rows[1:]):
        for k in range(3):
            faces += [(a[k], a[(k + 1) % 3], b[(k + 1) % 3]), (a[k], b[(k + 1) % 3], b[k])]
    for k in range(3):
        faces += [(first, rows[0][(k + 1) % 3], rows[0][k]), (last, rows[-1][k], rows[-1][(k + 1) % 3])]
    # wound one way all over (rows run left, top, right), so the sign of one face's volume settles them all
    flip = sum(a.dot(b.cross(c)) / 6 for a, b, c in faces) < 0
    for a, b, c in faces:
        _face(p, WHITE, [a, c, b] if flip else [a, b, c])


def cyclone(centre, radius, turn):
    """Spiral arms of a storm as cloud spines: two arms winding in to the eye."""
    lat, lon = centre
    arms = []
    for arm in range(2):
        spine = []
        for k in range(7):
            f = k / 6
            r = radius * (1 - 0.82 * f)
            a = radians(arm * 180 + turn * 300 * f)
            spine.append((lat + r * sin(a), lon + r * cos(a) / max(0.3, cos(radians(lat))), 0.8 + (radius * 0.24) * sin(3.14 * min(f * 0.8 + 0.12, 1))))
        arms.append(spine)
    return arms


def clouds(p):
    patches = list(places.CLOUD_BANDS)
    for lat, lon, radius, turn in places.CYCLONES:
        patches += cyclone((lat, lon), radius, turn)
    with p.part("Clouds", pivot=(0, 0, 0), kind="spin", axis="z", limit=360):
        for k, spine in enumerate(patches):
            cloud(p, _stations(spine), 1.026 + 0.0035 * (k % 4), k)


def _surface(land_faces, d):
    """The point of the land surface under direction d, or None at sea."""
    for a, b, c in land_faces:
        hit = intersect_ray_tri(a, b, c, d, Vector((0, 0, 0)), True)
        if hit is not None and hit.dot(d) > 0:
            return hit
    return None


def _scatter(faces, city, spots, rng):
    """Add the lights of one city (lat, lon, count, spread) to spots, the first at its centre and the rest around it."""
    lat, lon, count, spread = city
    wanted, placed = (count + 1) // 2, 0
    for attempt in range(wanted * 8):
        if placed == wanted:
            return
        off = 0 if attempt == 0 else spread * (0.4 + 0.6 * placed / wanted) + 0.3
        # seeded modelling variation, not security
        a, r = rng.uniform(0, 6.283), off * rng.uniform(0.5, 1.0)  # NOSONAR
        at = _surface(faces, mesh.direction(lat + r * sin(a), lon + r * cos(a) / max(0.3, cos(radians(lat)))))
        if at is not None and all((at - q).length >= 0.018 for q, _ in spots):
            spots.append((at, 0.0155 if placed == 0 and count >= 4 else 0.0108))
            placed += 1


def light_places(sphere, where, high):
    """Where the lights stand: points on the land, scattered round each city, none on top of another."""
    faces = [[sphere.points[i] * high[i] for i in t] for t, w in zip(sphere.triangles, where) if w is not None]
    rng = random.Random(1969)
    spots = []
    for city in places.CITIES:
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
        tip = at + up * 0.008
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
    clouds(p)
    obj, coll = p.finish()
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


def moon_shape():
    """The Moon's triangulation, its triangles' colours and its points' radii."""
    rings = _rings(places.MARIA, 9.0)
    seas = len(rings)
    radius_of, floors = {}, []
    for lat, lon, r in places.CRATERS:
        sides = 10 if r > 6 else 8
        for scale, height in ((1.45, 0.0), (1.0, 0.0062), (0.66, -0.0022)):
            ring = _crater(lat, lon, r, scale, sides)
            radius_of.update({tuple(round(x, 5) for x in q.normalized()): MOON + height for q in ring})
            rings.append(ring)
        middle = mesh.direction(lat, lon)
        radius_of[tuple(round(x, 5) for x in middle)] = MOON + (0.001 if r > 7 else -0.003)
        floors.append(middle)
    fill = floors + mesh.icosphere(6)
    sphere = mesh.Sphere(rings, fill, MOON_POLE, clear=2.0)
    radii = [radius_of.get(tuple(round(x, 5) for x in q), MOON) for q in sphere.points]
    colours = []
    for t in sphere.triangles:
        colour = "hair_grey"
        if any(sphere.inside(sphere.rings[k], t) for k in range(seas)):
            colour = "fur_grey"
        for n in range(len(places.CRATERS)):
            rim, floor = (sphere.rings[seas + 3 * n + k] for k in (1, 2))
            if sphere.inside(floor, t):
                colour = "rock"
            elif sphere.inside(rim, t):
                colour = WHITE
        colours.append(colour)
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
        common.export_fbx(coll, f"Assets/Art/Global/Space/{name}.fbx", sockets=False)
    props_lib.write_interactions()
    print("planets done")


if __name__ == "__main__":
    run()
