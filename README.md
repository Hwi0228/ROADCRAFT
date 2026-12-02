# Roadcraft — Path-based Road Design for Inkscape

Roadcraft is an Inkscape extension for conceptual street redesign. Draw or select a road centerline and generate an editable road cross-section that follows the path.

## Path-based Road Builder

- Select one open SVG path as the road centerline.
- Supports line, cubic Bézier, smooth cubic, quadratic and smooth quadratic segments.
- Generates editable SVG paths for carriageway, median, sidewalks, cycleways, parking, lane markings and curb edges.
- Configure one-way or two-way operation, lanes per direction, lane width, median, parking, cycleways and sidewalks.
- Preserves the source centerline as a hidden guide and stores generated-road metadata.

Road dimensions are in metres and converted to SVG user units at 96 dpi. The selected centerline must already be drawn at the intended document scale.

## Workflow

1. Import a map or aerial image.
2. Draw an open road centerline with the Bézier tool (B).
3. Select exactly that path with the Selector (F1).
4. Open Extensions → Roadcraft → Roadcraft — Road Builder.
5. Configure the road cross-section and apply.
6. Edit the generated group and child paths with Inkscape's normal tools.

## Road-network geometry (new)

The pure-Python module `extensions/roadcraft_network.py` adds reusable network primitives:

- Endpoint/segment snapping with a configurable tolerance (`snap_point`).
- Catmull–Rom curve smoothing through control points (`smooth_polyline`).
- Conceptual roundabout geometry with a central island and configurable approaches (`build_roundabout`).
- Schematic four-loop cloverleaf interchange geometry (`build_cloverleaf`).

These functions return editable SVG path descriptions and are covered by the geometry unit tests. The **Junction Designer** extension (`Extensions → Roadcraft → Roadcraft — Junction Designer`) exposes roundabout and cloverleaf generation in Inkscape. Set the document-space center coordinates and the relevant dimensions in the extension dialog. The layouts are conceptual drafting primitives; the cloverleaf is shown in plan view and does not model bridge elevations or ramp weaving analysis.

## Visual symbol library

The symbols/roadcraft-symbols.svg file contains original vector symbols for cars, buses, trucks, trees, crosswalks, cycleways, arrows, bollards, traffic signals, benches and planters. Copy it into Inkscape's user symbols directory (the path is shown in Edit → Preferences → System) and restart Inkscape. Open the Symbols panel to browse and drag symbols onto the drawing.

## Current limitations

- One selected open path per run.
- Supports SVG path commands M/L/H/V/C/S/Q/T and relative variants. Arc commands and multiple subpaths are not supported yet.
- Paths with a non-identity transform attribute are rejected to avoid silently misaligned geometry.
- Junction transitions, roundabouts, traffic signals and automatic lane connections are not yet generated as connected geometry.
- Automatic raster calibration and export presets are follow-up milestones.
- Conceptual visualization only; not a traffic simulator or construction-design package.

## Development

Run geometry tests without Inkscape:

    python -m unittest discover -s tests -v

The extension runtime uses Inkscape's bundled inkex package.
