# OrkForge (OpenRocket to Fusion 360) 

## Install
1. Unzip. In Fusion: Utilities > Add-Ins > Scripts and Add-Ins.
2. Add the `OpenRocketImporter` folder (the + button), then Run.
3. Click **Convert ORK file** in the Add-Ins panel and pick a file.

Output goes to `fusion_export/` next to your file: a `.f3d`, an STL per part, and a `_report.txt`.

## Supported
Nose cones, body tubes, transitions, shoulders, inner tubes, couplers, centering rings,
bulkheads, engine blocks, launch lugs, trapezoidal/elliptical/freeform fins with tabs.

## Limits
- No fin slots, fin cant, clusters, rail buttons, tube fins, pods or boosters beside the core.
- Motors, recovery gear and mass objects are left out.
- Clipped transitions are approximate. A small internal lip may be added to fuse shoulders.
- Dimensions are nominal: no print clearances. STL units/orientation: check in your slicer.
- Parts are sketch-based and editable, but not linked to named parameters.

## Verify
Compare overall length and diameters with OpenRocket, and check wall strength, before printing or flying.

## Test
`python3 tests/test_ork.py` (parser only; runs without Fusion)
