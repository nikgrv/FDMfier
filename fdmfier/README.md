# FDMfier for Blender

By Nikita Goryainov - nik.grv. Licensed under GPL-3.0-or-later.

Turn a closed mesh into an FDM-style replica with rounded layers, patterned
infill, and optional supports, skirt, and brim. FDMfier slices the evaluated
mesh and joins the extrusion profiles into a continuous surface. Geometry Nodes
controls the layer reveal and imperfections on that surface.

## Install

Requires Blender 5.2 or later. See the release notes for runtime testing.
Intel Macs require a custom Blender build with Python 3.13.

### Blender Extensions

Open **Edit → Preferences → Get Extensions**. Allow online access if prompted, search for **FDMfier** and click **Install**. To upgrade, click **Refresh Remote**, then **Update** next to FDMfier when an update is available. [View FDMfier on Blender Extensions](https://extensions.blender.org/add-ons/fdmfier/)

### GitHub ZIP

Download the unified ZIP or the package for your platform from [GitHub Releases](https://github.com/nikgrv/FDMfier/releases/latest). To install or upgrade, open **Edit → Preferences → Add-ons**, choose **Install from Disk** in the menu and select the ZIP. Enable FDMfier if needed.

## Quick start

Select a solid mesh in Object Mode. Open the 3D Viewport sidebar with **N**
   and choose **FDMfier → Generate**.

The add-on places the preview over the source at the same scene scale and
hides the source. Repair keeps the result in place as well.
Use **View → Frame Selected** for a closer look.

## Use

- **Layer Mode** offers Fixed, Adaptive and Weight Paint. Adaptive uses thinner layers on shallow slopes. In Weight Paint, select a vertex group. Higher weights produce thinner layers. Preview the contours before generating. Blue means coarse and red means fine. Blender’s X-Ray toggle shows hidden contours.
- **Advanced** includes extrusion width, material transfer, seam placement, profile samples and, for Adaptive Cubic, Adaptivity. Zero gives uniform Cubic. The default is 75%. Higher values allow larger cells inside the print.
- **Seam Mode** offers Off, Aligned, Rear, Random and Painted. For Painted, select a vertex group to mark the preferred join. Adjust Seam Size and regenerate.

- **Simulated Print Size** sets the longest dimension used to calculate slicing
  detail and defaults to 70 mm. The finished preview is scaled back to the source's
  scene size. World Z is the build direction.
- **Advanced → Profile Samples** sets how many cross-sections shape each bead.
  Choose **4** for a draft, **7** for balanced detail, or **10** for the default
  profile. Lower values make smaller meshes while preserving wall count and layer
  height. Click **Regenerate** to apply the change.
- In Edit Mode, select a flat face or coplanar faces on the outside of the
  source mesh and click **Lay on Selected Face** to put them at world Z = 0.
  It uses the edit mesh before modifiers. **Auto Orient** is available in
  Object and Edit Mode. It scores candidate orientations on the evaluated
  mesh by overhang area, bed contact, and build height. Both actions rotate
  and place the source object. Regenerate an existing preview after reorienting.
- Set layer height, extrusion width, wall lines, and separate top and bottom
  layer counts. Surface patterns include alternating lines, parallel lines,
  concentric, Hilbert Curve, Archimedean Chords, and Octagram Spiral.
  Sparse infill also offers Grid, Triangles, Concentric, Honeycomb, Gyroid,
  Cubic, Cross 3D, and Adaptive Cubic.
- Gyroid, Cubic, and Cross 3D change with slice height. Adaptive Cubic uses
  smaller cells near the model’s surfaces and larger cells inside. Its density
  sets the finest cell spacing. Cross 3D uses FDMfier’s own fractal construction,
  so its paths can differ from Cura’s. Infill at 100% uses solid alternating lines.
- The vertex estimate uses source bounds, slice settings, and bead resolution.
  Complex contours and support routing can make the actual count differ.
  **Repair / Remesh Copy** welds vertices and fills holes on a copy. If that
  fails to close the mesh, it tries voxel remeshing. Generate from the repaired
  copy. The original and its live preview are hidden.
- **Brim** adds attached tracks around the outside of the first layer. Set
  **Brim Width** in simulated print millimeters. With both enabled, the skirt
  starts beyond the brim.
- **Generate** builds a continuous mesh with rounded layers, patterned
  surfaces, and air gaps between sparse infill tracks. Assign a translucent
  material directly to the preview. The status bar shows generation progress.
  Press **Esc** to cancel.
- **More Imperfections** controls Surface Variation, Stringing, Droop, Z Banding, Elephant’s Foot and Under-Extrusion. Set the master slider to zero to disable all six without losing the mix.
- **Transfer Face Materials** is enabled by default. Each generated face inherits the closest source face’s material. Supports have their own slot.
- **Filament** offers PLA, PETG, Silk, Matte and Translucent. Select a slot, choose a finish and adjust Color and SSS. Silk blends two editable colors across each layer. To inspect the shader, select its group in the Shader Editor and press Tab.
- When supports are enabled, **Overhang Angle** measures the minimum angle
  from vertical. Horizontal undersides are 90°. Tree branches share trunks
  that taper gradually toward the bed and widen as they carry more tips.

This is a visual FDM replica for closed mesh solids, including meshes with holes
through the solid and disconnected shells. Features thinner than the extrusion
width can disappear. Supports are sampled and can start on the build plate or a lower shelf.
Enable **Build Plate Only** to restrict Standard and Tree supports to the bed.
Increase **Support Spacing** if support generation reaches its limit.
A value of 0 uses automatic spacing. Obstructed overhangs may receive partial coverage. The add-on does not produce
printer toolpaths or G-code. For dense previews, increase layer height or
extrusion width if generation reaches a geometry budget.

## Build and verify

From the workspace root, using Blender 5.2 or later as `blender`:

```sh
blender -b --command extension build --source-dir ./fdmfier --output-dir . --split-platforms
export BLENDER_USER_RESOURCES="$(mktemp -d)"
blender -b --command extension install-file -r user_default -e ./FDMfier-1.3.0-macos_arm64.zip
blender -b --python-exit-code 1 --python tests/smoke.py
blender -b --python-exit-code 1 --python tests/infill.py
blender -b --python-exit-code 1 --python tests/solid.py
```

The install command shows the Apple Silicon ZIP as an example. Choose the ZIP
for the system you're testing. The Linux x64 package includes CPython 3.13
and 3.14 wheels for pyclipper 1.4.0. The macOS and Windows packages include
CPython 3.13 wheels. Blender selects the wheel for its own Python version.
Third-party license notices are included inside the wheels.

Use a local 3DBenchy STL to check the 250-layer Gyroid reveal and the lower
hull across all infill patterns.

```sh
blender -b --python-exit-code 1 --python tests/benchy.py -- /path/to/3DBenchy.stl
blender -b --python-exit-code 1 --python tests/benchy.py -- /path/to/3DBenchy.stl --all-patterns
```

