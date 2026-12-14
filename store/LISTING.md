# FDMfier

- **Developer** Nikita Goryainov - nik.grv
- **Version** 1.2.0
- **Category** Modeling
- **Compatibility** Blender 5.2 or later. The Linux x64 package includes wheels for Python 3.13 and 3.14.
- **License** GPL-3.0-or-later

## Short description

Turn a Blender mesh into an FDM print preview with rounded layer lines, patterned infill, and adjustable imperfections.

## Overview

Set the layer height, wall count, and infill, then generate a mesh ready to render. The preview keeps rounded layer lines and patterned surfaces, with air gaps between sparse infill tracks. Neighboring wall lines join into a continuous shell for translucent renders.

Choose separate patterns for the top and bottom, add Standard or Tree supports, and include a skirt or brim. **Visible Layers** exposes a cross-section of the print. **Imperfections** adds surface variation, stringing, and overhang sag, with an optional vertex-group mask.

For complex models, open **Performance → Profile Samples**. Choose **4** for a quick draft, **7** for balanced detail or **10** for the default profile. Lower settings reduce mesh size while keeping the layer height and wall count.

## How to use

1. In Object Mode, select a closed mesh. Press **N** in the 3D Viewport and open the **FDMfier** tab.
2. Set the print options and click **Generate**. The render-ready preview appears in place with the source hidden.
3. Adjust **Visible Layers** and **Imperfections** live. Click **Regenerate** after changing print settings or updating an older preview.
4. Assign materials in **Material Properties** and render the preview directly. Standard and Tree supports use a separate material slot. **Remove Preview** restores the source.

## Submission

Build with `blender --command extension build --source-dir ./fdmfier --split-platforms`. Upload the four platform ZIPs individually under version 1.2.0. Each package bundles the matching pyclipper wheel or wheels and license notices. FDMfier runs offline.

Suggested image caption — Print preview with a concentric top pattern, rounded layer ridges, and a first-layer brim.
