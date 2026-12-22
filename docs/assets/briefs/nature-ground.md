# Grass, weeds, wildflowers and ground clutter (issue 139, third part)

What a game scatters by the hundred so that open ground is not bland. Continues `nature.md`. The catalogue had none of these before (only cut flowers in a vase and houseplants). Generators (planned): `art/scripts/scatter_lib.py` (blades, leaves, flower heads, layouts), `nature_grass.py`, `nature_weeds.py`, `nature_flowers.py`, `nature_clutter.py`. Sizes are of common North American and European plants from general knowledge, not looked up one by one; blades and stems are 2-3 times real thickness, because a true 4 mm blade vanishes at game distance.

## Rules for everything scattered
- **Budget**: a single plant 30-150 triangles, a patch or strip 300-800. One material (the palette).
- **Solid**: blades and leaves are closed solids, never flat cards or pictures, so nothing vanishes from behind. A grass blade is three-sided, widest at the foot and pointed: a **spike** (4 triangles, straight) or a **bent blade** (10: its tip part turns at most 40 degrees, and its middle keeps about 80 % of the foot's width).
- **Origin on the ground at z = 0, roots below it**: single plants go down to -0.05, patches of 0.5 and 1 m to -0.08, of 2 m and strips to -0.12, so that a slope shows no gap. The part below ground is only the lower end of blades and stems.
- **A patch's size is its footprint on the ground** (the extent below 5 cm); blades arch out over it, further for the taller kinds. A strip's length is measured the same way.
- **Grass patches**: uneven clumps of 3 to 14 blades (feet spread over 4 to 10 cm) on a jittered grid, denser and thinner by a slow noise, mostly spikes (90 %). Wind-bent patches are 70 % leaning spikes and 30 % bent blades, in clumps of 4 to 7 (twice as many clumps), feet drawn out along the wind, all within 12 degrees of it. A tussock stands on a low dark foot (`dark_brown`, `wood_dark`) with short dead stubs (`tan_uniform`) pointing up and out, and is upright spikes, a few half-height spikes leaning 15-35 degrees, and arching blades that leave the foot 30-50 degrees from upright and turn to 60-95, lengths varied by a quarter (the one blade that turns more than 40 degrees). Within 800 triangles a 2 m patch holds about 170 blades: it is tufts with ground showing between them, meant to lie on grass-coloured ground with turned copies overlapping, not to cover it.
- **No visible edge**: a patch's outline is ragged, it is densest and tallest in the middle, thins out and gets shorter towards the rim, and single blades stand outside it. No patch looks square or round from above; turned copies placed 60 % of a patch apart close up.
- **No grid, no rosette**: turns by the golden angle with jitter, three blade lengths at least, a common lean (wind) of 5-15 degrees with exceptions.
- **Seasons are paints**, not models: Spring, Summer (as built), Dry, Autumn, Frost. All kinds share the same part names (`Blades`, `Shaded blades`, `Seed heads`, `Stems`, `Leaves`, `Petals`, `Flower centre`), so that a game can switch them together.
- **Wind is the game's**: no Sway clip. A rig would stop the engine from drawing hundreds of copies in one call (README, "Instancing and batching"). Bend a vertex by its height above the origin, squared; roots at or below 0 do not move. This works because every plant's origin is on the ground.

## Group 5: grass (`nature/grass/<kind>`), 60 models
Nine kinds, each with three single tufts (`_01` to `_03`: different blade count, spread and lean) and three patches (`_Patch_01` 0.5 m, `_02` 1 m, `_03` 2 m).

| Kind, id | Height (m) | What tells it apart |
|---|---|---|
| Lawn `NT_GrassLawn` | 0.06-0.09 | short, upright, even, blunt mown tips |
| Medium `NT_GrassMedium` | 0.18-0.28 | soft arcs in all directions |
| Meadow `NT_GrassMeadow` | 0.45-0.7 | tall thin blades of mixed length, a few stems with narrow heads |
| Dry `NT_GrassDry` | 0.25-0.4 | `straw` and `hay`, stiff, some blades broken over |
| Wind-bent `NT_GrassWind` | 0.3-0.45 | every blade swept one way in a strong curve |
| Tussock `NT_GrassTussock` | 0.35-0.5 | a dense fountain on a raised brown foot |
| Seeding `NT_GrassSeed` | 0.5-0.8 | thin stems with loose drooping seed heads above low blades |
| Wild wheat `NT_GrassWheat` | 0.6-0.8 | upright ears with short bristles, golden |
| Marsh `NT_GrassMarsh` | 0.6-0.9 | broad stiff dark blades, folded, some with a small brown bead cluster (sedge) |

Strips (`NT_GrassStrip_01` to `_06`), ends ragged so that they follow on from each other: 01 short, 1 x 0.12 m, and 02 short, 2 m, for path edges (one straight-cut side); 03 medium, 1 m, and 04 tall, 2 m, for walls (flat back, leaning out); 05 dry, 2 m, and 06 meadow, 2 m, for fence lines (both sides ragged, taller at the middle line).

**Dense patches** (`NT_Grass<Kind>_Dense_01` to `_03`: 0.5, 1 and 2 m, for every kind), so that a field needs fewer copies. One closed, ragged cushion of short grass 1-3 cm proud, highest in the middle, its outline 6 to 9 uneven tongues, its side going 3 cm below ground at the rim and its underside down to the root depth further in, its top irregular triangles that undulate, mottled in two blade colours (dry and wheat: straw and hay). On it: short spikes all over, blades along the whole rim, and the clumps of an ordinary patch (lawn: short spikes only). At most 800 triangles (0.5 and 1 m) or 1,200 (2 m). Footprint as for patches. Lay them three quarters of a patch apart (1.5 m for the 2 m ones: 99 % of the ground is covered; at 1.8 m bare diamonds are left) with random turns; wind grass all in the same direction.

**Grass triangle ceilings**: a tuft 150; a patch or strip 800; a dense patch 800 (0.5 and 1 m) or 1,200 (2 m). Higher for two kinds. Tussock: tuft 185; 2 m patch 950; dense 930 (0.5 m), 960 (1 m), 1,400 (2 m). Marsh: tuft 190; patch 1,000 (1 m), 1,150 (2 m); dense 1,190 (0.5 m), 1,150 (1 m), 1,700 (2 m).

## Group 6: weeds (`nature/weeds/<kind>`), 26 models
Triangle budget: 30-150 for a single plant; up to 220 for Dandelion_04; 250 for Thistle_02; 300 for Dock_01, Nettle_01, Burdock_01, Ragweed_01 and Crabgrass_01; 400 for Dandelion_01/02; 450 for Dandelion_03, Thistle_01, Bindweed_01/02 and Crabgrass_02; 600 for Nettle_02, the chickweed mats and the crack weeds.

| Id | Size (m) | Recognised by |
|---|---|---|
| `NT_Dandelion_01..04` | 0.2 wide, 0.18-0.25 high | toothed flat rosette with 01 yellow flowers, 02 clocks (a see-through globe of spokes), 03 bud, flower and clock together, 04 rosette only |
| `NT_Thistle_01..03` | 1.0 / 0.6 / 0.12 high | purple brush on a spiny cup: 01 branched, 02 single, 03 flat first-year star |
| `NT_Dock_01..02` | 0.9 / 0.3 high | long wavy leaves, rust-red seed spire; 02 leaves only |
| `NT_Plantain_01..02` | 0.2 wide | oval ribbed leaves flat on the ground, thin rat-tail spikes; 02 narrow-leaved |
| `NT_Nettle_01..02` | 0.8 / 0.45 high | square stem, opposite toothed leaves in crossed pairs, shrinking upwards; 02 a clump |
| `NT_Burdock_01..02` | 1.2 / 0.35 high | huge heart-shaped leaves, round burs; 02 first year |
| `NT_Ragweed_01..02` | 0.8 / 0.4 high | deeply cut leaves, green flower spikes |
| `NT_Chickweed_01..02` | 0.3 / 0.5 wide, 0.06 high | low mat of tiny paired leaves, white star flowers |
| `NT_Bindweed_01..02` | post 1.1 high / 0.6 wide | arrow leaves and white trumpets winding up a wooden post; 02 creeping |
| `NT_Crabgrass_01..02` | 0.4 / 0.6 wide | flat star of jointed stems, finger-like seed heads |
| `NT_CrackWeeds_01..03` | 0.5-1.0 long | a crooked line of weeds with nothing under it but their own roots, to lay on a crack: 01 grass, 02 mixed, 03 round an inside corner |

## Group 7: wildflowers (`nature/flowers/<kind>`), 28 models
Each kind: `_01` single, `_02` a second single of another shape (age, height), `_03` a clump of 4-7.

| Kind, id | Height (m) | Recognised by |
|---|---|---|
| Daisy `NT_Daisy` | 0.3 | white rays, yellow domed centre |
| Poppy `NT_Poppy` | 0.45 | four crumpled red bowl petals, dark centre; hanging hairy bud, seed capsule |
| Clover `NT_Clover` | 0.12 | three-part leaves with a pale chevron, pink-white globes |
| Cornflower `NT_Cornflower` | 0.55 | fringed blue ray over a scaly bulb, thin grey-green leaves |
| Buttercup `NT_Buttercup` | 0.35 | five glossy yellow cupped petals, split leaves |
| Lupin `NT_Lupin` | 0.8 | tapering spire of whorled flowers, wheel-shaped leaves |
| Goldenrod `NT_Goldenrod` | 0.9 | arching one-sided yellow plumes, narrow leaves |
| Yarrow `NT_Yarrow` | 0.5 | flat white plates of tiny flowers, feathery leaves |

Mixed patches with some grass: `NT_FlowerPatch_01` 0.5 m, `_02` 1 m, `_03` 2 m summer mix (daisy, poppy, cornflower), `_04` 1 m gold (goldenrod, yarrow, buttercup). A patch has at most three flower colours, clustered in twos and threes, not one of each evenly mixed.

**Triangles**: a single up to 220, a clump up to 600, the 0.5 m patch up to 800, a 1 m patch up to 1,000 and the 2 m patch up to 1,600; goldenrod, whose plume is a solid mass, a single up to 350 and a clump up to 800. Clumps and patches use simpler heads than singles. In the 1 m and 2 m patches a head is one solid of about 20 triangles, drifts of 3-5 overlap with mixed heights (about 33 heads in the 2 m patch), and the grass, which has all the triangles the heads leave, is single spikes in uneven clumps over the whole footprint, with no hole over 50 cm.

**Heads** are up to 1.8 times real size, domed or cupped, petals closed thin solids, each head tilted 10-35 degrees and turned its own way. Across: daisy 9 cm, poppy 12-14 cm, clover globe 2.5-3 cm, cornflower 9-10 cm, buttercup 7 cm, yarrow plate 14 cm, lupin spire 30 cm long. Stems are 5-12 mm thick (clover 5 mm).

**Colours**, at most five to a kind: daisy `label_white`, `paint_yellow`, `corn_green`; poppy `label_red`, `black`, `corn_green`; clover `pink`, `label_white`, `corn_leaf` (stems and chevron); cornflower `wing_blue`, `alien_violet`, `corn_green` and grey-green `siding_green` / `fabric_green`; buttercup `paint_yellow`, `golden`, `corn_green`; lupin `alien_violet`, `grape_purple`, `corn_green`; goldenrod `paint_yellow`, `golden`, `corn_green`; yarrow `label_white`, `cream`, `corn_green`, `fabric_green`; leaves `grass` and `leaf_dark` in all of them. A patch has more, for its three flower colours.

## Group 8: ground clutter (`nature/clutter/<kind>`), 32 models
| Id | Size (m) | Recognised by |
|---|---|---|
| `NT_LeafLitter_01..03` | 0.5 / 1.0 / heap 0.6 | curled single leaves of three shapes and three colours, some on edge |
| `NT_Twigs_01..02` | 0.5 / 0.9 | forked sticks lying across each other, each on the ground or on another |
| `NT_Gravel_01..02` | 0.5 / 1.0 | angular small stones, thinning outwards (`NT_Pebbles_01` is the river kind) |
| `NT_PineNeedles_01..02` | 0.5 / 1.0 | thin needle pairs in a low mat with two cones |
| `NT_SmallFern_01..03` | 0.35 wide | 5-7 simple fronds under 150 triangles each |
| `NT_Moss_01..03` | 0.3 / 0.6 / strip 1.0 | merged low domes in two greens |
| `NT_Ivy_01..04` | mat 0.8, wall 1.0 x 1.2, post 1.1, corner | five-pointed lobed leaves on brown runners |
| `NT_Bramble_01..03` | 0.6 / 1.2 / 2.0 strip | arching thorny canes that root again, three-part leaves, red and black berries |
| `NT_LowShrub_01..04` | 0.4-0.7 high | 01 heather-like, 02 juniper spreading flat, 03 rounded leafy, 04 bare twigs |
| `NT_DirtPatch_01..03` | 0.6 / 1.2 / 2.0 | thin irregular earth, 1-2 cm proud, feather edge, clods and a few blades |
| `NT_WornPath_01..03` | 2.0 x 0.8 straight, bend, end | trodden earth between ragged grass rims; the joining ends are the same outline |

Generator: `art/scripts/nature_clutter.py`.

- **Triangles**: small pieces up to 300 (small ferns, the 0.5 m twigs), patches of 0.5 to 1 m up to 800, 2 m patches, paths and the post ivy up to 1,200, shrubs up to 600. Higher: the 1 m pine needles 1,000, the rounded leafy shrub 900, the wall and corner ivy 1,400, the brambles 1,000, 1,500 and 1,800 (0.6, 1.2 and 2 m). Wall and corner ivy have no backing sheet: larger dark leaves lie under the others.
- **Low shrubs**: heather a flat lumpy green cushion 0.6 wide of three merging humps (two greens, darker low down), coloured only by about 140 upright flower spikes 6-9 cm long standing over it down to 30 % of its height (60 % violet, 20 % each purple and pink, in loose clumps), 0.26-0.30 high in all (up to 900 triangles); juniper flat boughs 0.9 wide and about 0.25 high; the leafy one wider than high (0.75 x 0.5); bare twigs 0.5 high.
- **Colours**: at most five to a kind, no see-through swatches. Leaves and blades take the grass greens, so the season swaps work.
- **Resting**: loose things (leaves, sticks, stones, needles) lie on the ground or on each other. Earth, moss and path edges go 2 to 5 cm below the ground; stems and canes of plants go 5 cm (bramble 7 to 10 cm) below it.
- **Origin**: on the ground at the middle, except wall ivy (on the wall plane y = 0, bottom middle), corner ivy (where the two walls meet, on the ground; the walls are the planes y = 0 and x = 0, the room on the -x, -y side) and the paths (middle of their grid cell). The footprint of the post ivy is the post with its leaves.
- **Path joining rule**: every path piece fills a 2 x 2 m cell with the origin in the middle, and joins at the middle of a cell side. The straight joins the -x and +x sides, the bend the -x and +y sides (a quarter circle of 1 m radius), the end the -x side and stops narrows smoothly but unevenly over its last 1.2 m to about 0.2 m and ends in one blunt tip at x = 0.6, its sides sinking to 5 mm, the grass denser and further in towards the tip. At a joint the earth has the same cross section in all three, symmetric about the middle, so pieces join at any quarter turn: (across, height) in m = (±0.36, -0.03), (±0.27, 0.016), (±0.13, 0.012), (0, 0.006), and the floor at -0.05 under (±0.36). Between joints the edges run in long shallow tongues (0.6 to 0.9 m wide). Grass tufts stand on both edges, none in a joint. The path and the dirt patches are near shades of brown only.

## The meadow
`out/meadow.py` (scratch) sets a 6 x 6 m meadow only from these models, random turn (wind grass: one direction for all) and size 0.85-1.15, with one worn path through it, and prints the instances and the triangle total. It is judged from eye height (1.7 m), from a game camera at 45 degrees and from above: no repeats that catch the eye, no patch edges, no bare squares, colour in drifts.

## Colours
Blades `grass`, `leaf_dark`, `corn_leaf`; dry `straw`, `hay`, `tan`; heads `hay`, `fabric_brown`; petals `label_white`, `label_red`, `paint_yellow`, `wing_blue`, `alien_violet`, `pink`; earth `dirt`, `dark_brown`; litter `rust`, `food_orange`, `fabric_brown`. Seasons as swaps: Spring `apple_green` / `corn_green`; Dry `straw` / `hay`; Autumn `golden` / `rust`; Frost `siding_green` / `label_white`.
