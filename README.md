# Roadcraft for Inkscape

Roadcraft is an early-stage Inkscape extension toolkit for conceptual road layout and interchange drafting. It combines editable SVG geometry with OpenStreetMap road context.

## MVP features

- **Import OSM roads as editable SVG paths** using a user-supplied geographic bounding box.
- **Optional raster reference image**: embed a local image that covers the same bounding box. The image is placed below the vector road layer.
- **Create road presets**: generate straight or curved road corridors with configurable lane count, lane width, and elevation level.
- **Elevation-aware layers**: generated road layers are named with their conceptual level (for example, `Z +8.0 m`). This is 2D drafting metadata, not a 3D model.
- **Hybrid workflow**: use presets for a quick start, then edit the resulting SVG paths with Inkscape's Node tool.

## Requirements

- Inkscape 1.2 or newer (1.3+ recommended)
- Python 3 available to Inkscape's extension runner
- Network access for OSM import
- Inkscape provides `inkex`. The OSM importer uses Python’s default trusted CA store; installing `certifi` is recommended if that store is missing or outdated.

## Install

1. In Inkscape, open **Edit → Preferences → System** and locate **User extensions**.
2. Open that directory in your file manager.
3. Copy the contents of this repository's `extensions/` directory into the user extensions directory. Keep `roadcraft_core.py` beside the two `.inx` files and scripts.
4. If OSM import reports `CERTIFICATE_VERIFY_FAILED`, install or update `certifi` in the **same Python environment used by Inkscape**:

   ```bash
   python -m pip install --upgrade certifi
   ```

   Roadcraft automatically uses the `certifi` CA bundle when that package is available. Otherwise, it uses Python’s default CA store. TLS certificate verification is never disabled.
5. Restart Inkscape.

The installed directory should contain:

```text
extensions/
  roadcraft_osm.inx
  roadcraft_osm.py
  roadcraft_road.inx
  roadcraft_road.py
  roadcraft_core.py
```

The menu entries appear under **Extensions → Roadcraft**.

## Import OSM roads

1. Choose **Extensions → Roadcraft → Import OSM Roads**.
2. Enter a bounding box as `west,south,east,north` in decimal degrees (WGS84).
3. Optionally provide a local raster image whose bounds match the entered bounding box.
4. Run the extension.

The extension queries the Overpass API for OSM ways tagged `highway=*` and creates editable SVG paths. The geographic coordinates are projected locally around the bounding-box center using an equirectangular approximation, at a drafting scale of 1 SVG millimetre per ground metre (nominal 1:1000).

### Bounding-box example

```text
127.0000,37.5000,127.0100,37.5070
```

The optional raster image is **user-provided**; Roadcraft does not download OSM raster tiles. If the image is sourced from OpenStreetMap or another provider, retain the provider's required attribution and comply with its licence and usage policy.

## Create a road preset

1. Choose **Extensions → Roadcraft → Create Road Preset**.
2. Set the road length, lane count, lane width, elevation, and shape.
3. Run the extension.
4. Use Inkscape's Node tool to reshape the generated road path.

The MVP creates a schematic road corridor with an asphalt casing, road surface, and lane markings. The elevation value is stored as SVG metadata and included in the layer name; it does not create a 3D bridge or tunnel mesh.

## Limitations

- OSM import is limited to a user-defined bounding box and depends on public Overpass service availability and rate limits.
- OSM ways are imported as centerline strokes, not surveyed road boundaries.
- Raster reference images are local files supplied by the user and are assumed to cover the exact bounding box.
- The projection is intended for small local project areas, not large regions.
- Road presets are conceptual drafting aids, not construction-ready engineering designs.
- This MVP does not calculate superelevation, vertical curves, structural clearances, drainage, sight distance, or traffic capacity.

## Development

Run the pure geometry tests with:

```bash
python -m unittest discover -s tests -v
```

The extension scripts require Inkscape's `inkex` module and are intended to be launched by Inkscape.

## Data and attribution

© OpenStreetMap contributors. OSM data is available under the Open Database License (ODbL). See <https://www.openstreetmap.org/copyright>.

Roadcraft is an independent project and is not affiliated with OpenStreetMap or Inkscape.
