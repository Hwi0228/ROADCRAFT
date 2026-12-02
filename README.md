# Roadcraft — Street Design Toolkit for Inkscape

Roadcraft is an independent Inkscape extension for conceptual street redesign and road visualization. It follows the workflow of visual road-design toolkits: place reusable road and intersection assets over a reference image, edit the SVG, and export from Inkscape.

## Current toolkit

- **39 road presets**: two-way streets, avenues, boulevards, one-way streets, expressways, rural and residential roads, cycleways, bus lanes, parking, transit streets, pedestrian spaces, trails, ramps and divided arterials.
- **8 intersection templates**: four-way, T, offset, signalized, slip-lane, diamond, diverging-diamond and partial-cloverleaf.
- **7 roundabout templates**: mini, single-lane, two-lane, turbo, compact, large and custom multi-lane.
- **Road markings**: crosswalk, stop line, bicycle symbol, turn arrows and lane dashes.
- **Street objects**: car, bus, truck and bicycle silhouettes.
- **Scale reference**: record a known SVG distance and its real-world distance as document metadata.
- **Editable SVG**: assets are grouped SVG objects with descriptive labels and metadata.

## Workflow

1. Open a map, aerial photo, or screenshot in Inkscape using **File → Import**.
2. Open **Extensions → Roadcraft → Roadcraft — Street Design Toolkit**.
3. Select a tab and asset preset, then click **Apply** to insert it into the current layer.
4. Move, rotate, recolor, resize, duplicate and reshape the generated SVG groups using native Inkscape tools.
5. Use the **스케일** tab to store a known-distance reference. Export the final image using Inkscape's normal PNG or SVG export.

## Important limitations

- This is a conceptual visualization toolkit, not a traffic simulator or civil-engineering design system.
- Presets are original parametric starter geometry, not copies of Streetcraft Studio's proprietary assets.
- The scale tab records a real-world scale reference in document metadata. It does not yet calibrate or resample an imported raster image automatically.
- The extension dialog inserts one selected asset per Apply action; it is not a persistent drag-and-drop dock. Use Inkscape's selector to position and transform inserted assets.
- Road/intersection templates are schematic and must not be treated as construction-ready designs or as verified against local road standards.

## Install

1. In Inkscape, open **Edit → Preferences → System** and locate **User extensions**.
2. Copy all files from this repository's `extensions/` folder into the user extensions folder.
3. Restart Inkscape.
4. Open **Extensions → Roadcraft → Roadcraft — Street Design Toolkit**.

## Development

Run tests with:

```bash
python -m unittest discover -s tests -v
```

The extension uses Inkscape's bundled `inkex` runtime.
