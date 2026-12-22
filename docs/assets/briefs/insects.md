# Insects: ant and caterpillar segments

Scope: body segments of `GN_Ant_01` and `GN_Caterpillar_01` (issue: "body segments don't look right"). Other insects were checked for the same fault, see the end.

| Member | Real anatomy (reference: standard entomology texts, a worker carpenter ant is about 6 to 13 mm, a late-instar caterpillar 3 to 5 cm) | Before | Verdict |
|---|---|---|---|
| Ant | Three body parts: head, mesosoma (thorax and the first abdominal segment, carries all six legs), gaster; joined by a narrow petiole (waist node). Elbowed antennae, mandibles. | Three blobs that touched only at points, no waist, the rear leg pair sat at the very end of the mesosoma, against the gaster, no mandibles, short antennae. | Wrong shape: fixed (petiole added, mesosoma lengthened, legs on the mesosoma, mandibles, longer elbowed antennae). |
| Caterpillar | Head capsule, 3 thoracic segments with 3 pairs of true (jointed) legs, 10 abdominal segments with prolegs on abdominal segments 3 to 6 and claspers on the last; 13 body segments in all. | Seven identical beads with gaps between them, a leg stub on every segment, no true legs. | Wrong shape: fixed (11 overlapping segments: 3 thoracic with thin legs, 8 abdominal, 4 proleg pairs, a clasper pair, head capsule). The real count of 13 is cut to 11 to hold the triangle budget. |

Budget: ant 368 (a 14 mm insect with antennae, under the animal class floor on purpose), caterpillar about 800 triangles (animal class, 500 to 1,000). Moving parts: `Leg_*`, `Head`, `Seg1..` as before; the ant gains `Antenna_L` and `Antenna_R` bones.

Source: general entomology references (ant: head, mesosoma, petiole, gaster; caterpillar: head, 3 thoracic and 10 abdominal segments); no images were copied. Variants and family members: none added here (colour variants such as a red fire ant or other caterpillar colours are a later batch).

Other insects (read in the script, not rendered): ladybug, beetle, firefly, honeybee, moth, dragonfly, spider each have a body that overlaps its neighbours and legs on the thorax, so nothing else needed changing here.

## Fly clips: still bodies (issue #96)
A bee, wasp, housefly or mosquito beats its wings 200 or more times a second and a dragonfly a few dozen, and none of their bodies visibly bobs (the dragonfly's is very stable in flight), so their Fly clips move only the wings (and the dragonfly's hind wings against its fore wings); the body bone does not move. A butterfly or moth flaps slowly and does rise and fall, but gently: 3 mm (was 6 mm) for the butterfly, whose whole model is 25 mm tall with its wings up, and 2 mm (was 4 mm) for the moth, with 3 and about 2 degrees of pitch (the moth's 6-frame loop peaks a little under its 2.5). The wing beat is a stylised 3 to 6 Hz (8 to 4 frames at 24 fps: the butterfly 3 Hz, the moth and dragonfly 4 Hz, the bee, wasp, fly and mosquito 6 Hz; the GLB samples start one 60 fps step late, so the loops play about 10 % slower, 2.9 to 5.5 Hz), not the real rate, which aliases at 60 fps; the viewer draws the wings sharp, so the beat is not blurred.

## Redrawn from scratch (2026-12-21)
All 27 insects and arachnids were drawn again: closed faceted bodies with colour in the surface, bent tapered legs, eyes on every head, 340 to 700 triangles. Lengths are the ones the models already had (the real ones); widths and heights are pushed where the shape reads better. What makes each one recognisable at 256 px:

| Model | Length (mm) | Recognised by |
|---|---|---|
| Ladybug | 12 | red dome, fat black spots, white cheeks |
| Green beetle | 30 | metallic domed back split by a black seam, wide collar, clubbed feelers |
| Firefly | 13 | amber tail, red collar with a black mark |
| Scarab | 27 | navy dome, shovel head with teeth, broad legs |
| Stag beetle | 43 | two huge branched jaws |
| Weevil | 11 | long down-curved snout with elbowed feelers |
| Honeybee | 16 | gold and black rings, fuzzy dark thorax with a gold collar |
| Wasp | 21 | yellow and black rings, pinched waist, sting, yellow legs |
| Butterfly | 81 span | wide black-bordered wings with white spots, big eyes |
| Moth | 48 span | broad swept grey wings with a pale zigzag, feathery combs |
| Dragonfly | 61 | goggle eyes, long banded needle tail, four flat wings |
| Housefly | 7 | two huge red eyes, striped grey back, swept wings |
| Mosquito | 8 | needle proboscis, very long thin legs, slim banded body |
| Ant | 14 | three beads on a thin waist, pincers, elbowed feelers |
| Aphid | 5 | plump green pear with two black rear pipes |
| Caterpillar | 36 | beaded green body, yellow spots, red face |
| Cockroach | 55 | flat glossy oval, very long feelers |
| Cricket | 38 | black head, knees above the back, long tail spikes |
| Grasshopper | 52 | huge folded jumping legs, long face |
| Mantis | 62 | raised folded forelegs, triangle head with wide-set eyes |
| Earwig | 22 | rear pincers, short wing covers |
| Stink bug | 20 | shield shape with a pale pointed shoulder and triangle |
| House spider | 27 span | tiny body on very long thin legs |
| Wolf spider | 44 span | stout, striped, two big front eyes |
| Orb-weaver | 40 span | big round abdomen with a cross of pale-orange spots |
| Jumping spider | 11 span | stocky, two huge eyes, white palps and back patch |
| Scorpion | 55 | two claws and a curled banded tail with a sting |

Shapes: `art/scripts/insect_shapes.py` (shared parts and registry), `insects_beetles.py`, `insects_flyers.py`, `insects_crawlers.py`, `arachnids.py`.

**Markings are part of the surface.** A spot, stripe, vein or glint is never a piece standing on the body: it is a mark (`disc`, `facet`, `patch`) passed to the surface it is on, which is cut along its outline (`insect_marks.py`). Draw a mark inside one face where it can be: that costs a few triangles, crossing edges costs many. Patterns are the same left and right (`side(n, j)` counts faces from the top). Wing covers that lie on the back are built with `cover()`, which follows the body under it. Araneus diadematus: a line of pale spots down the middle of the abdomen with a bar across its widest part. `tests/test_insect_markings.py` holds both rules.

Looks checked against photographs viewed on Wikipedia and Wikimedia Commons; nothing was saved or copied.
