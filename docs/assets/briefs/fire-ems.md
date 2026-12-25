# Brief: US fire apparatus and ambulances

This is the **US** set (models tagged `us`). Maps elsewhere would get their own sets, handled one country at a time; none is built now.
What differs by country (lamp colours, lettering, paint and stripes) is one table, `COUNTRIES`, at the top of the script.


## Warning lamps

**Ambulances**, from the federal specification KKK-A-1822F, section 3.8.2.1 (1): twelve fixed **red**, one fixed **white** (clear) and
one fixed **amber**. Upper corners of the box; the white centred between the two front upper reds (or ahead of the box on the cab
roof); the amber centred between the two rear reds; grille reds at least 0.76 m up, below the windscreen and at least 0.46 m apart;
intersection reds high on the front fenders. No blue. The specification also accepts NFPA 1901 or SAE J2498 systems, so real
ambulances differ. Its lamp table is a picture that was not read: two front, two rear, two per side, two grille and two fender reds is
our split of the twelve.

**Fire apparatus**, NFPA 1901 (2, 3): colour by zone, for vehicles of 7.6 m or more. Red anywhere; white not to the rear and off when
parked at a scene; amber anywhere but the front while responding; blue allowed by the standard but state law decides: Washington
permits rear blue on fire vehicles since 2022, California reserves blue for police (4, 5). The set uses **red, a white in the middle of
the cab bar, amber at the rear centre**, which is legal nearly anywhere. Rear blue can be a later variant. No 50-state survey was made.

**1970s ambulance**: before the specification's systems: a few red beacons. Not researched further.

## Family

Sizes are the rough models' length x width (with mirrors) x height, against the references.

| Model (proposed id) | Reference, m | Rough, m | What makes it read | Lamps |
| --- | --- | --- | --- | --- |
| Type I (GV_Ambulance_TypeI_01) | heavy pickup chassis-cab with a 4.0 m box (6); no overall length found | 7.3 x 2.5 x 2.8 | pickup bonnet and cab, separate tall box, stripe, dual rear wheels, rear step | 14 |
| Type II (GV_Ambulance_TypeII_01) | high-roof van, 6.0 long, 2.5-2.8 high (7, 8) | 6.4 x 2.5 x 2.7 | one-piece van, raised roof, short sloped nose, two rear doors | 14 |
| Type III (GV_Ambulance_TypeIII_01) | cutaway van with a box, about 7 x 2.4 x 2.8; bigger than GV_Ambulance_White_01 (5.8) | 7.6 x 2.5 x 2.8 | van nose, cab hump into the box, compartments | 14 |
| 1970s (GV_Ambulance_Classic_01) | long luxury-car chassis conversion, about 6 m (9); figures not confirmed | 6.7 x 2.0 x 2.1 | very long and low, raised rear roof, long windows, chrome, beacons | 4 |
| Pumper (GV_Fire_Pumper_01) | 9.9-10.4 x 2.5 x 3.05 (10, 11) | 10.0 x 3.0 x 3.0 | cab forward, pump panel with gauges, hose bed, ground ladders, suction hose | red, white, amber |
| Aerial (GV_Fire_Ladder_01) | rear-mount; 9-12 ft high, longer than a pumper (11); no rear-mount figure found | 12.3 x 3.0 x 3.5 | turntable, three-section ladder over the cab, stabilisers, tandem axles | the same |
| Tanker (GV_Fire_Tanker_01) | 9.1-12 long (11), about 3 high (12) | 9.6 x 2.8 x 2.9 | big oval tank, bonneted cab, suction hose, dump valve, tandem axles | the same |
| Brush truck (GV_Fire_Brush_01) | heavy pickup chassis with a small tank and pump; no dimensions found | 6.6 x 2.5 x 2.7 | pickup cab, flatbed, white tank, hose reel, brush guard | the same |
| Chief's SUV (GV_Fire_Chief_01) | full-size SUV, about 5.4 x 2.05 x 1.9 (from memory, to be checked) | 5.6 x 2.5 x 2.1 | SUV with light bar, stripe, FIRE | the same |
| 1950s engine (GV_Fire_Classic_01) | about 8 x 2.4 x 2.7 (13); dealer figures disagree | 7.7 x 2.4 x 2.6 | rounded bonnet and fenders, open cab, running boards, bell, hose bed | red beacons |

## Paint (palette names)

Ambulances default to white with `label_red` stripes and lettering, each type with its own stripe layout (I one broad band, II a band
and a pinstripe over it, III two equal bands, 1970s one thin belt line); blue and orange are paints (the specification's own scheme is
orange with blue lettering (1)). Fire: `label_red` with `paint_white` stripe and `gold` lettering; fittings are `golden`, so that a paint
of the lettering leaves them. Lamp lenses have swatches of their own; headlamps are `label_white`.

No red cross on white, no Star of Life (both protected, although the specification asks for the Star of Life), no department names.

## For the real models

Doors that open, cabs with seats and wheel, a walk-in patient room with stretcher and bench, roll-up or hinged compartments that hold
things, an engine under the bonnet or a tilting cab, each warning lamp its own node (`vehicle_lamps`; L, R, C grouping is not enough
if an engine flashes them singly), and a ladder whose turntable turns, whose bed lifts and whose two fly sections slide out (about 30 m
extended). Budget 7,000 to 14,000 triangles.

## The models

All ten are built: the ambulances and pumper from `rescue_vehicles.py` and `rescue_pumper.py`, the other six from
`rescue_fire2.py` and `rescue_staff.py`, with shared parts in `rescue_parts.py`. The pumper's rear crew doors end flat above
the wheel arch.

| Model | Parts that move or hold things | Attached to |
| --- | --- | --- |
| Type I, III | 4 wheels (rear dual), 2 cab doors, hood over the diesel, 4 lockers, kerb side door, 2 rear doors, 2 cabinet doors, stretcher slot, 4 seats | frame rails; box on mounts; bumpers on irons |
| Type II | as above without lockers | one body on frame rails |
| Pumper | 4 wheels, 4 cab doors, engine hatch, 8 lockers, 5 seats; pump panel, hose bed, ground ladders, suction hoses | frame rails |
| Ladder | pumper's cab; tandem rear; Turntable (turns), LadderBed (lifts, rides on it), Fly_1 and Fly_2 (slide), 4 Outriggers (slide) with 4 drop Jacks, 2 lift rams (cylinder and rod, following the bed), 8 lockers | torque box to the frame |
| Tanker | bonneted 2-door cab, hood, tandem rear; oval tank with FIRE, 4 low lockers, walkways, suction hose, dump valve | tank on saddles |
| Brush | bonneted cab, flat bed, white tank, pump, HoseReel (turns), 2 lockers, brush guard | bed on frame posts |
| Chief | the deputy's SUV in red with white roof, FIRE cut into the front doors | agency cars' platform |
| 1970s | V8 hood, 2-door cab, raised rear roof with windows, 2 rear doors, stretcher, fins, chrome, beacons | frame rails |
| 1950s | rounded hood (two side-opening halves) and fenders, open cab with 2 doors, dash, pedals and glove box, Bell on the bumper (swings), 2 lockers, running boards, round rear fenders, pump panel, hose bed | frame rails |

## Sources

(1) https://www.alabamapublichealth.gov/ems/assets/gsa.kkk.1822f061915.pdf
(2) https://legislature.vermont.gov/Documents/2020/WorkGroups/House%20Transportation/Bills/H.112/Written%20Testimony/H.112~Ken%20Morton~NFPA%20Large%20Apparatus%20Lighting%20Requirements~4-10-2019.pdf
(3) https://piercemfg.com/pierce/blog/fire-apparatus-emergency-warning-lights
(4) https://lawfilesext.leg.wa.gov/Law/WSR/2022/21/22-21-031.htm
(5) https://www.chp.ca.gov/CommercialVehicleSectionSite/Documents/IB%20Warning%20Lights%20and%20Flashing%20Lights.pdf
(6) https://www.boston.gov/sites/default/files/file/2026/11/Boston%20EMS%20Ambulance%20RFI.pdf
(7) https://penncare.net/demers-ambulance/ford-transit/
(8) https://www.fromtheroad.ford.com/content/dam/fordmediasite/us/en/library/2026/specs/2026_Ford_Transit_Specs.pdf
(9) https://www.thedrive.com/vintage/4415/11-facts-about-the-ghostbusters-ecto-1-you-never-knew
(10) https://piercemfg.com/hubfs/FDIC%202025/Spec%20Sheets/Pumpers/42733/EnforcerTM%20PUCTM%20Pumper.pdf
(11) https://www.jdpower.com/cars/shopping-guides/what-are-the-dimensions-of-firetrucks
(12) https://www.emanuelco-ga.gov/DocumentCenter/View/993/Emanuel-County-3000-Gallon-Tanker-Engine---RFP-11325
(13) https://www.fentonfire.com/equipment/1960-american-lafrance-pumper-u0968/

Low-poly fire engines and ambulances by others were not looked at; do that, with a reference card, before the real models.
