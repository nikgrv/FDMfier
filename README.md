<div align="center">

# FDMfier

Turn a Blender mesh into a render-ready FDM print with rounded layer lines, patterned infill and adjustable imperfections.

[![Latest release](https://img.shields.io/github/v/release/nikgrv/FDMfier?label=release&color=2563eb)](https://github.com/nikgrv/FDMfier/releases/latest)
[![Blender 5.2 or later](https://img.shields.io/badge/Blender-5.2%2B-e87d0d?logo=blender&logoColor=white)](#download)
[![GitHub downloads](https://img.shields.io/github/downloads/nikgrv/FDMfier/total?label=GitHub%20downloads&color=475569)](https://github.com/nikgrv/FDMfier/releases)
[![Blender Extensions downloads](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fnikgrv%2FFDMfier%2Fbadges%2Fdownloads.json&query=%24.downloads&label=Blender%20Extensions%20downloads&logo=blender&color=orange)](https://extensions.blender.org/add-ons/fdmfier/)
[![Software license: GPL v3 or later](https://img.shields.io/badge/license-GPL--3.0--or--later-475569)](LICENSE)

**[Download the latest release](https://github.com/nikgrv/FDMfier/releases/latest)** · **[Blender Extensions](https://extensions.blender.org/add-ons/fdmfier/)** · **[Usage guide](docs/USAGE.md)** · **[Changelog](CHANGELOG.md)**

<img src="docs/images/benchy-animation.gif" alt="Animated layer reveal of a Benchy print preview" width="500">

</div>

FDMfier makes a closed mesh look like it came off an FDM printer. Set the layer
height, walls, and infill, then add supports or a little stringing. Generate
creates a render-ready preview at the source model’s size and position.

[Read what’s new in 1.3.0](docs/releases/1.3.0.md).

## Download

Requires **Blender 5.2 LTS or later**.

### Blender Extensions

Open **Edit → Preferences → Get Extensions**. Allow online access if prompted, search for **FDMfier** and click **Install**. To upgrade, click **Refresh Remote**, then **Update** next to FDMfier when an update is available. [View FDMfier on Blender Extensions](https://extensions.blender.org/add-ons/fdmfier/)

### GitHub ZIP

Download the unified ZIP or the package for your platform from [GitHub Releases](https://github.com/nikgrv/FDMfier/releases/latest). To install or upgrade, open **Edit → Preferences → Add-ons**, choose **Install from Disk** in the menu and select the ZIP. Enable FDMfier if needed.

| Platform | ZIP suffix | Blender’s Python version |
| --- | --- | --- |
| Apple Silicon | `macos_arm64.zip` | 3.13 |
| Windows x64 | `windows_x64.zip` | 3.13 |
| Linux x64 | `linux_x64.zip` | 3.13 or 3.14 |
| Intel Mac | `macos_x64.zip` | 3.13, via a compatible custom Blender build |

## Quick start

1. In Object Mode, select a closed mesh and open the 3D Viewport sidebar with
   **N**. Choose **FDMfier**.
2. Set the layer height, wall count, and infill, then click **Generate**. The
   result is ready to render in place, and the source object is hidden.
3. Drag **First Layer** and **Last Layer** to reveal a section of the print. Choose a filament and adjust **Imperfections** live.
4. Click **Hide Generated Model** to change print settings, then **Regenerate**. **Remove Preview** restores the source.

[Full usage guide](docs/USAGE.md)

## Print examples

<table>
<tr>
<td width="50%"><a href="docs/images/benchy-blue.jpg"><img src="docs/images/benchy-blue.jpg" alt="Blue translucent Benchy with glowing layer lines" width="100%"></a></td>
<td width="50%"><a href="docs/images/fir-green.jpg"><img src="docs/images/fir-green.jpg" alt="Green fir ornament with spiraling ridges" width="100%"></a></td>
</tr>
<tr>
<td width="50%"><a href="docs/images/lantern-amber.jpg"><img src="docs/images/lantern-amber.jpg" alt="Amber lantern with a glowing honeycomb interior" width="100%"></a></td>
<td width="50%"><a href="docs/images/spinning-top.jpg"><img src="docs/images/spinning-top.jpg" alt="Orange spinning top with visible horizontal layers" width="100%"></a></td>
</tr>
</table>

Example renders © 2026 Nikita Goryainov. All rights reserved. [Render licensing](docs/images/LICENSE.md)

<table>
<tr>
<td width="50%"><img src="docs/images/benchy_green.png" alt="Green Benchy with regular layer lines" width="100%"></td>
<td width="50%"><img src="docs/images/benchy_green_imp.png" alt="Green Benchy with visible print imperfections" width="100%"></td>
</tr>
<tr>
<td>Imperfections off</td>
<td>Imperfections on</td>
</tr>
</table>

## Infill and surface patterns

Choose each surface pattern independently, then regenerate the preview.

![Ten orange cutaway spheres comparing Lines, Parallel Lines, Grid, Triangles, Concentric, Honeycomb, Gyroid, Cubic, Cross 3D and Adaptive Cubic](docs/images/infill_examples.png)

| Infill | Top and bottom surfaces |
| --- | --- |
| Lines · Parallel Lines · Grid · Triangles · Concentric · Honeycomb | Alternating Lines · Parallel Lines · Concentric |
| **Gyroid · Cubic · Cross 3D · Adaptive Cubic** | **Hilbert Curve · Archimedean Chords · Octagram Spiral** |

Adaptive Cubic makes smaller cells near model surfaces and larger cells inside.
Its density sets the finest cell spacing. Cross 3D uses FDMfier’s own fractal
construction, so its paths can differ from Cura’s.

Choose **Advanced → Adaptivity** to control the interior spacing of Adaptive Cubic. At zero, the pattern matches Cubic.

## Adjust the print

Choose Fixed, Adaptive or Weight Paint under **Layer Mode**. Preview variable layers before generating. Blue contours show thicker layers and red contours show finer detail.

| Control | What you can change |
| --- | --- |
| Layers and walls | Layer height, extrusion width, wall count, and separate top and bottom layer counts |
| Imperfections | Surface variation, stringing, and droop, with an optional vertex group mask and invert control |
| Supports | Standard or Tree, an overhang angle threshold, and Build Plate Only |
| Bed adhesion | Skirt loops and offset, or brim width |
| Live preview | First Layer, Last Layer and Imperfections in viewport and render |
| Performance | Profile Samples · 4 for Draft, 7 for Balanced, 10 for the original detail (default) |
| Preparation | Lay on Selected Face, Auto Orient, a vertex estimate, and Repair / Remesh Copy |

Slicing changes take effect on **Regenerate**. Live Geometry Nodes controls
update immediately. Default settings use a **70 mm simulated print size**,
**0.30 mm layers**, **two wall lines**,
**15% Grid infill**, and **four top and bottom layers**.

## Materials and translucency

![Translucent Benchy with visible FDM layers](docs/images/benchy_transparent_100.png)

Generation connects neighboring extrusions into a continuous shell with
rounded layer ridges. The selected wall count sets the shell thickness, while
spaces between sparse infill tracks remain hollow. **Transfer Face Materials** is on by default. Supports have a separate material slot.

Choose **PLA**, **PETG**, **Silk**, **Matte** or **Translucent** per slot. Silk blends two editable colors across each layer. Adjust colors and SSS in the sidebar or open the editable shader group in Blender’s Shader Editor.

FDMfier creates visual replicas for renders. Use a dedicated slicer to prepare
printer toolpaths and G-code. The input should be a closed mesh solid. See the
usage guide for thin features, support coverage, and geometry limits.

## Performance comparison

![Side-by-side translucent Benchy renders and timings for FDMfier 1.0.9 and 1.1.1](docs/images/benchy-performance-comparison.jpg)

In the 1.0.9 to 1.1.1 comparison above, processing dropped from **9m 58s to 1m 59s** and rendering
from **9m 42s to 5m 40s**. Total time dropped from **19m 40s to 7m 39s**,
about **61% less time**.

In a separate [1.2.0 benchmark](docs/releases/1.2.0.md), generating a 70 mm Gyroid Benchy took **92 seconds**, down from **138 seconds** in 1.1.3.

## Performance improvements

FDMfier 1.2.0 uses NumPy to speed up preview generation. The default **10 profile samples** preserve rounded layer lines and fused walls for translucent renders. For complex models, choose **4 (Draft)** or **7 (Balanced)** under **Advanced → Profile Samples** to generate a smaller mesh.

| Approach | Benchy generation time | What we learned |
| --- | ---: | --- |
| Python solver in 1.1.3 | 138.2 s | Baseline for the experiments. |
| **NumPy connected components (Current)** | 91.7 s | Improved on NumPy batching while keeping the Apple Silicon ZIP at about 312 KiB. |
| NumPy batching | 97.2 s | Substantial speedup with identical mesh output using Blender's bundled NumPy. |
| Shapely for point-in-polygon checks | 94.7 s | Faster individual checks, with little effect on total generation time. |
| SciPy for connected components | 84.2 s | Faster graph processing, with an Apple Silicon ZIP of about 20 MB. |
| Compiled solver prototype | 82.5 s | Fastest in the Benchy tests. |

Local tests used Blender 5.3.1 on Apple Silicon and a 70 mm Benchy with 15% Gyroid infill, two walls and 10 profile samples. Timings cover generation only. Most experiments had one Benchy run per build, so small differences may vary between runs. Mesh buffers matched across the tested builds at these settings.

The Blender Extensions release keeps FDMfier’s own code in Python. It uses NumPy bundled with Blender and ships pyclipper as an unmodified PyPI wheel.

Have an idea for making generation faster or using less memory? Feel free to suggest an approach or share a benchmark in [GitHub Issues](https://github.com/nikgrv/FDMfier/issues).

[Usage and build instructions](docs/USAGE.md) · [Release history](CHANGELOG.md) · [Report an issue](https://github.com/nikgrv/FDMfier/issues)

## Credits

Made by **Nikita Goryainov — nik.grv**. The software is licensed under [GPL-3.0-or-later](LICENSE). [Example renders are excluded](docs/images/LICENSE.md).

Thanks to [@wonderrozz-coder](https://github.com/wonderrozz-coder) for diagnosing and testing the [Linux Python 3.14 installation fix](https://github.com/nikgrv/FDMfier/issues/1).

FDMfier uses [NumPy](https://numpy.org/) bundled with Blender for mesh generation and [pyclipper](https://github.com/fonttools/pyclipper) for polygon clipping and offsets.

