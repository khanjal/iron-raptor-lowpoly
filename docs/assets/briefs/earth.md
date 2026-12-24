# Earth and Moon

For a co-op alien game: the Earth turns outside a mothership's windows and behind the menu, so it is seen large. Script: `art/scripts/planets.py` (outlines in `planet_coasts.py`, climate, cities, clouds and the Moon's features in `planet_places.py`, the triangulation in `planet_mesh.py`). Catalog group `planets`; tests `tests/test_planets.py`.

## Models

| Id | What | Size |
|---|---|---|
| `SP_Earth_Day_01` | the planet by day: blue sea with darker open water and lighter shelves, green, forest, tan and yellow desert, brown mountains, white ice; low coasts with sand sides, pale blue ice sides | radius 1.0 m at the land surface |
| `SP_Earth_Night_01` | the same planet by night: dark blue sea, dark green-grey land, pale ice, warm city lights, dark blue-gray clouds | radius 1.0 m |
| `SP_Moon_01` | light grey highlands, darker seas, raised crater rims | radius 0.27 m (the real ratio) |

## Not floor-standing

The origin is at the **centre**, north is +Z and longitude 0 faces -Y (towards the viewer, east to the right), in Blender; in a GLB that is +Y north and longitude 0 towards +Z. A game scales the Earth and the Moon by the same number. The radius is that of the land; the storms reach 1.03 m.

## Parts

| Part | Size | Sits on |
|---|---|---|
| body | sea at 0.9965 m, land at 1.000 m, mountains 1.002 m | itself: coast walls join sea and land, the surface is closed |
| `Clouds`, `Clouds_B`, `Clouds_C` | ragged closed patches, 1 to 17 degrees across (some ringed, some with tails, flecks round them), 1.014 to 1.018 m: a usual day, a clear one and an overcast one | over the body without touching it; each turns about the north pole (`spin` on Blender's Z); option group "Clouds" (A shown, B, C, none) |
| `Storm_N_01`, `_02`, `_03`, `Storm_S_01` | a ringed eye and two fine spiral arms, 3 to 5 degrees in radius, 1.022 to 1.027 m | above every band, so nothing cuts when the bands turn; origin in the storm's middle, its outward axis is Blender's local Z, the node's +Y in the GLB and the FBX; option group "Storms" (on, off) |
| `CityLights` (night) | flat hexagons, 2 to 7 mm across (about 480: a dense core on each great urban area, strings along coasts, then other cities) | lying 0.8 mm over the land; its own mesh, offered as the "City lights" option (On, Off) |

## Weather

The weather is a layer of its own, so a game can change it: show one set of bands or none, turn the set slowly about the poles, and treat each storm separately (turn it on itself, move it over the globe by rotating it about the planet's center, scale it, hide it).

- `Storm_N_*` belong north of the equator, `Storm_S_01` south of it; moved across, they would wind the wrong way.
- On itself a northern storm turns anticlockwise seen from above about its outward axis, a southern one clockwise (its `spin` axis points inward). The arms trail behind: followed outward from the eye they wind clockwise in the north, anticlockwise in the south.
- The arms run into their storm's eye, which the clipping audit lists (two per storm); that is the joint.

## What makes it recognisable

- The outlines: Florida, Italy, the Horn of Africa, India, Japan, Great Britain, Baja California, New Zealand, Greenland, Antarctica.
- The Sahara, Arabia and the Australian interior as yellow-tan areas; the boreal forest; Greenland and Antarctica white.
- By night, lights in the cities where they really are: the US east coast, Europe, India, east China, Japan, Korea, the Nile as a line, Brazil's coast.
- Cloud bands over the equator and the two storm belts, with a few spiral cyclones.
- The Moon's near side: the large western sea (Procellarum, Imbrium), Serenitatis to Fecunditatis, Crisium, Tycho with its rays, and Copernicus; craters in four sizes. The far side has almost no sea.

## Simplifications

Coastlines are hand-typed from general knowledge (no map data was used), about 470 points, the Arctic ice sheet's edge among them; narrow straits are widened or closed, small islands left out. The Moon's craters are placed by the model's own layout and only roughly by the real ones. The coast is a single step, with no beaches or height map.

## Triangles

As shown (the default choices), Earth by day is about 5,300 triangles and by night about 7,200 (body 2,920, storms 580, the rest clouds and lights); the Moon about 1,950.
