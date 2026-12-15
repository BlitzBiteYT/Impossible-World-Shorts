# Render, package and test

Create a clean collection directory outside Git. For each Asset_01_Name style folder supply Name_Master.blend, Name.glb and applicable Textures, Materials, Props, LOD, Individual_Angles, Reference_Sheets, Cinematic_Renders, Animation_Tests and Documentation. Mark reusable Blender collections as assets, generate thumbnails and test appending into a clean scene. Pack dependencies. Provide real files only.

## PNG specifications

Render the same finished model for all views. Use a fixed orthographic camera, consistent scale and ground alignment, slate-blue background, soft contact shadows and clean antialiasing. Try a broad warm front-left key #FFE6CF, cool right fill #C4DCFF and warm rear rim #FFCEAB. Avoid heavy bloom, depth blur, distracting labels and cropping. Each sheet is 4096 × 2048 in a 4 × 2 grid of 1024-square panels.

- A presentation — front, right, rear, front three-quarter, left, top, rear three-quarter, feature detail. For a character use front, right, rear, three-quarter, run, sit, surprise and face detail.
- B turnaround — rotate the same neutral model around vertical in 45-degree steps from 0 through 315. Export each angle individually as transparent RGBA PNG too.
- C functional — when applicable show scale, actual R6 interaction, alternate poses, motion endpoints and intermediate positions, interior cutaway or off/on comparisons. A standing scale dummy alone cannot validate use.
- Include a hero PNG per model and Collection_Preview.png showing all items. Render Vertical_Demonstration.png at 1080 × 1920 using a perspective camera, real setting, foreground, action and background depth. Fill the frame with a relevant moment at character height. Keep temporary staging separate.

## Evidence

Run Blender in a clean background process with auto-execution disabled. For a batch use the bundled audit from the skill directory, replacing the paths with absolute ones.

    blender -b --factory-startup --disable-autoexec --python-exit-code 1 --python scripts/audit.py -- /path/to/collection /path/to/audit.json

Compare imported bounds and geometry to the expected assets. The audit checks readability and basic geometry only. Inspect materials, missing dependencies, pivots and motion separately. Scrub through full movement including intermediate frames. Check open clearances and test poses with an actual R6 rig. Inspect representative close-ups, mobile framing and all rendered sheets. Verify dimensions, alpha, file integrity and matching identity across angles. Correct and retest failures.

Write Asset_Manifest.json with unique ID, name, category, version, dimensions, meshes, triangles, materials, controls, interactions, reusable props, LODs, dependencies, story uses, paths, limitations and results per asset. Include README.txt for import and controls. In Validation_Report.txt record evidence per test for count, originality, geometry, materials, interaction, animation, file reopening, presentation and delivery. Use PASS, FAIL, NOT TESTED or NOT APPLICABLE. Keep post-upload verification in a separate receipt so the archived bytes stay unchanged. ZIP the collection, test extraction and compare the manifest with delivered files. Preserve partial work and identify missing deliverables explicitly.
