# Reptilian (`GP_Reptilian_01` to `_07`): a new design

A redraw from nothing. Kept: id, file name, facing -Y, origin on the floor, 2.012 m, the humanoid skeleton (no tail or jaw joints), the 15 clips, the eye joints, both hand slots, the rig's finger joints. Budget 2,000-2,500 triangles.

## What it is

An intelligent, dangerous being that builds starships. No film, game or series character is copied.

**Folklore and reports.** Older tales have many reptile-folk with no one shape (serpent beings such as the nāga, crocodile and turtle figures). Modern "reptoid" reports, which are unverified and tied to conspiracy theory, mostly describe something tall (about 2 m or more), powerful, upright, unclothed and scaled, some with a tail and unusual eyes. Slit pupils are a common convention in pictures; the text sources read here do not establish them.

**Real reptiles** (looked at on encyclopedia pages, nothing saved):
- Monitor lizards: a long tapering muzzle, deep towards the jaw hinge; eyes high on the sides under a ridge; a round ear drum behind the jaw; pale underside, dark back with bands and spots; a dark stripe through the eye.
- Crocodiles: teeth that show with the mouth shut, small against the head; rows of raised scales down the back.
- Horned lizards: a crown of backswept horns at the back of the skull, more along the jaw.
- Iguanas: a high domed skull, a throat fold, a crest down the neck.
- Vipers: a ridge that overhangs the eye, a broad jaw with a narrow neck behind.

## Features that do it

1. A real skull: a muzzle with depth ahead of the eyes, a jaw line to the hinge, nostrils at the snout's end, an ear drum.
2. A brow ridge that overhangs eyes set in the sides of the head, angled forward; gold iris, black slit that slides on the eye bones.
3. Backswept horns (a swept silhouette from every side, not ears or a hat).
4. A thick neck that runs into broad shoulders; deep chest, narrow waist, heavy tail.
5. A countershaded skin: dark back with saddles and tail bands, pale throat and belly plates, all colour in the surface.

## Two heads tried

- **A, monitor:** a long, narrow, smooth wedge; three pairs of slim horns from the brow and skull.
- **B, crowned:** a short, deep wedge, very broad at the jaw, under a crown of five pairs of horns.

Both were rendered large from the front, three-quarter, side and back. **B's skull was kept** (A read as a crocodile on a stalk; B has depth, a jaw and a face), with its five pairs of horns cut to three.

## Colours (palette names)

`roof_green` back, `mould` flanks and limbs, `wallpaper` throat and belly with `tan_uniform` seams between the plates, `dark_brown` saddles, brow shade, eye stripe, tail rings, arm bars and ear drum, `dead_wood` horns and scales with `horn_cream` tips and claws, `cream` teeth, `paint_yellow` iris in a `shadow` rim, `black` pupil, mouth line and nostrils.

## Sizes (rig units, before the uniform scale to 2.012 m; the head is then grown 1.08 about its pivot)

| Part | Size (w x d x h) | Place | Attaches to |
|---|---|---|---|
| Skull and muzzle, one loft | 0.28 x 0.40 x 0.22 | z 1.58-1.81, snout to y -0.27 | neck, which ends inside it |
| Neck | 0.36 to 0.12 across | z 1.40-1.725 | inside the torso and the skull |
| Eyes | iris 0.05 x 0.033, slit 0.01 x 0.02 | flat facet under the brow | the skull; slit on `Eye_L`/`Eye_R` |
| Horns, three pairs | 0.11-0.22 long | back of brow and skull | base sunk in the skull |
| Teeth | 0.01-0.02 long | along the lip line | base sunk in the lip |
| Torso, hips and legs, one skin | chest 0.54 wide, 0.36 deep | z 0.07-1.56 | |
| Tail | 0.20 across at the root, 1.0 long | from the hips to y 0.99 | root inside the hips, on `pelvis` |
| Back and tail scales | 0.03-0.05 | spine | base sunk in the skin |
| Arms, hands, feet | rig's joints | | arm root inside the torso; thumb joined to the palm |

## Paints

Six color boxes (`tools/catalog.py`, `PAINTS`): back and sides, bands, belly, belly lines, horns and claws (with the scales down the back), eyes. Presets after real reptiles: forest (as built), desert sand (horned and spiny-tailed lizards), river gray-green (crocodiles, water monitors), black with red bands (the Gila monster's warning coat), pale cave (an animal that has lost its color underground). The teeth, mouth line and eye rims are not painted.

## Built by

`fresh_people.CAST["reptilian"]` draws it with `reptilian_body.reptilian`, the head grown 1.08; the people group of `tools/build_site_assets.py` builds it (`ONLY=["reptilian"]`).

## Six other shapes (`GP_Reptilian_02` to `_07`)

One builder, `reptilian_body.reptilian`, with a `Look` each in `art/scripts/reptilian_shapes.py`: skull, horns, build, tail, hide and the parts laid over the body. Same skeleton, clip names, eye joints and hand slots. They must differ in outline at a distance, not only in color.

| Id | Shape | Height | Head | What tells it apart | Built from the real animal |
|---|---|---|---|---|---|
| 02 | heavy | 2.09 m | 1.12 | very broad neck and shoulders, short wide muzzle, broken spikes swept back, raised plates on the back and tail | horned lizards, crocodiles |
| 03 | slim | 2.03 m | 1.06 | narrow, long snout, sawtooth crest, long thin tail | gharials, basilisks |
| 04 | frilled | 1.96 m | 1.08 | a ribbed frill 0.53 wide round the neck, two-sided | frilled lizard |
| 05 | elder | 1.94 m | 1.08 | stoops (rounded back, head forward, short steps), one long curl of horn each side, a double-folded throat, old scars | old iguanas and tortoises |
| 06 | young scout | 1.42 m | 1.45 | a child's size: big head and eyes, short muzzle, nubs of horns, short curled tail | juveniles |
| 07 | smooth | 1.90 m | 1.05 | no horns, no tail, domed head, short muzzle, bare feet: can pass in a coat and hat | skinks, geckos |

Rules that hold them (`tests/test_reptilian.py`, `tests/test_reptilian_shapes.py`):

- **Plates lie on the skin:** each corner is cast onto the body and sunk 12 mm, and moves with the weights of the face under it, so that a plate never floats or lifts.
- **The frill** is on the Head bone, its root inside the back of the jaw and the neck, so it follows every turn and nod; its edge crosses the upper arms by up to 5 mm in `Crouch` and `CrouchWalk`.
- **Scars** are 6 to 8 mm grooves cut into the skin, not strips on it.
- **The elder's stoop and short stride** are in `art/data/gaits.json` (`_carriage`), applied to the same clips; the site's gait speeds take the stride into account.
- **The young one** walks with its own legs: clips are the same, the speeds scale with its size.

Each has six color boxes (back and sides, bands, belly and eyes on all; the other two go with its parts: belly lines, horns or plates, a crest or a frill, claws), its own colors as built (named first in the list of presets) and the five presets of the first one.
