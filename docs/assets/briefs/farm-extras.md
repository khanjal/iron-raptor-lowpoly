# Farm extras

Models for a farm map: a spruce for a forest, a bucket, corn, hedges, shed storage, a service pole and phone box, a plank bridge.
This brief grows with the set; each part is added here before it is built.

## Spruce (art/scripts/farm_conifer.py)

**Real thing.** A Norway spruce grown in a stand or at a field's edge: 9 to 11 m at this age, trunk 0.35 to 0.6 m at the foot, a
narrow cone of whorled boughs that hang and turn their tips, the lowest ones about 1.5 to 2 m up, a single pointed leader.

**Recognised by:** the pointed top; whorls with sky between their boughs; a jagged outline; a bare brown trunk at the foot.

**Use.** A forest of several hundred copies, so it comes in two: a near model (up to 400 triangles) and a distant one (up to 40),
with the same outline and average colour. The distant one is its own id, `NT_ConiferFar_01`, listed as the near one's variant: ids
end in `_01`, so a `_Far` suffix is not used. Origin on the ground at the trunk; the trunk runs 0.5 m below it for slopes. One
mesh, one material, no moving parts, no transparent cards.

**A distant version is held to three numbers** (`tests/farlod.py`, drawn from four sides at 30 m): mean colour and covered area
within 5 % of the near model's, outlines overlapping by more than 85 %.

**Colours:** `pine`, `plant_green` (the faces at the bough tips), `bark`.

**Low-poly direction.** Each whorl is one closed star of tented boughs with deep notches, not a cone; bough length, droop and
spacing vary.

| Model | Part | Size (m) | Where | Attaches to |
| --- | --- | --- | --- | --- |
| near | trunk, six sides | 0.54 across at -0.5, 0.50 at the ground, 0.10 at the top | z -0.5 to 8.9 | ground |
| near | seven whorls of 7, 7, 6, 6, 5, 5, 4 boughs | radius 2.08 to 0.74, tips hang 0.6 to 0.3 | 2.45 to 8.15 up | pierced by the trunk, each top inside the whorl above |
| near | leader, four-sided spire | 0.6 across, 1.25 high | 8.75 to 10.0 | over the trunk's top and the highest whorl |
| distant | trunk, three sides | 0.6 across at -0.5 | z -0.5 to 2.9 | ground |
| distant | five square pyramids, each turned against the one below | radius 2.15, 1.75, 1.47, 1.11, 0.63 | bases at 1.9, 3.0, 5.0, 6.0, 7.8; top at 10.0 | each base inside the pyramid below, the lowest on the trunk |
