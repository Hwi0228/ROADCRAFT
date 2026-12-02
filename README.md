# Roadcraft for Inkscape

Roadcraft is an Inkscape extension focused on drafting and editing road geometry. OSM import has been removed so the workflow stays focused on road design.

## Features

- **Tabbed Roadcraft dialog** with Road Add, Edit Selected Road, and Guide tabs.
- **Road creation**: create straight or curved road corridors with configurable length, lane count, lane width, and conceptual elevation.
- **Selected-road editing**: update the width, lane count, lane markings, and elevation metadata of a Roadcraft-generated road.
- **Editable SVG**: generated geometry remains native SVG paths and can be reshaped with Inkscape's Node tool.

Elevation is currently 2D metadata only; it does not generate 3D bridges or tunnels. The MVP road corridor uses stroked centerlines rather than surveyed road-edge geometry.

## Requirements

- Inkscape 1.2 or newer (1.3+ recommended)
- Python 3 available to Inkscape's extension runner
- Inkscape provides the `inkex` module

## Install

1. In Inkscape, open **Edit → Preferences → System** and locate **User extensions**.
2. Copy the contents of this repository's `extensions/` directory into that folder.
3. Restart Inkscape.
4. Open **Extensions → Roadcraft → Roadcraft — Road Design**.

The dialog contains three tabs. Use **도로 추가** to create a road. Use **선택 도로 편집** after selecting a Roadcraft-generated road path or its layer.

## Development

Run tests with:

```bash
python -m unittest discover -s tests -v
```

The extension scripts require Inkscape's `inkex` module and are launched by Inkscape.
