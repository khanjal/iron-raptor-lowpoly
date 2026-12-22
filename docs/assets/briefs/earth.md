# Earth and Moon

For a co-op alien game: the Earth turns outside a mothership's windows and behind the menu, so it is seen large. Script: `art/scripts/planets.py` (outlines in `planet_coasts.py`, climate, cities, clouds and the Moon's features in `planet_places.py`, the triangulation in `planet_mesh.py`). Catalog group `planets`; tests `tests/test_planets.py`.

## Models

| Id | What | Size |
|---|---|---|
| `SP_Earth_Day_01` | the planet by day: blue sea with darker open water and lighter shelves, green, forest, tan and yellow desert, brown mountains, white ice | radius 1.0 m at the land surface |
| `SP_Earth_Night_01` | the same planet by night: dark blue sea, dark green-grey land, pale ice, warm city lights | radius 1.0 m |
| `SP_Moon_01` | light grey highlands, darker seas, raised crater rims | radius 0.27 m (the real ratio) |

## Not floor-standing

The origin is at the **centre**, north is +Z and longitude 0 faces -Y (towards the viewer, east to the right), in Blender; in a GLB that is +Y north and longitude 0 towards +Z. A game scales the Earth and the Moon by the same number. The radius is that of the land; the clouds reach 1.05 m.

## Parts

| Part | Size | Sits on |
|---|---|---|
| body | sea at 0.986 m, land at 1.000 m, mountains 1.008 m | itself: coast walls join sea and land, the surface is closed |
| `Clouds` | closed patches, 1.022 to 1.048 m | over the body without touching it; turns about the north pole (`spin` on Blender's Z) |
| `CityLights` (night) | small pyramids, 11 to 16 mm | sunk 3 mm into the land; its own mesh, offered as the "City lights" option (On, Off) |

## What makes it recognisable

- The outlines: Florida, Italy, the Horn of Africa, India, Japan, Great Britain, Baja California, New Zealand, Greenland, Antarctica.
- The Sahara, Arabia and the Australian interior as yellow-tan areas; the boreal forest; Greenland and Antarctica white.
- By night, lights in the cities where they really are: the US east coast, Europe, India, east China, Japan, Korea, the Nile as a line, Brazil's coast.
- Cloud bands over the equator and the two storm belts, with a few spiral cyclones.
- The Moon's near side: the large western sea (Procellarum, Imbrium), Serenitatis to Fecunditatis, Crisium, Tycho and Copernicus. The far side has almost no sea.

## Simplifications

Coastlines are hand-typed from general knowledge (no map data was used), about 440 points; narrow straits are widened or closed, small islands left out. The Moon's craters are placed by the model's own layout and only roughly by the real ones. The coast is a single step, with no beaches or height map.

## Triangles

Earth by day about 4,000, by night about 4,800 (body 2,950, clouds 1,030, lights 860); the Moon about 1,900.
