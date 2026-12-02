# Roadcraft — Path-based Road Design for Inkscape

Roadcraft is an Inkscape extension for conceptual street redesign. Its core workflow is to draw or select a road centerline and generate an editable road cross-section that follows the path.

## First implementation milestone: Path-based Road Builder

- Select one open SVG path as the road centerline.
- Flatten line, cubic Bézier, smooth cubic, quadratic and smooth quadratic path segments.
- Generate an editable SVG group following the selected centerline.
- Configure one-way or two-way operation, lanes per direction, lane width, median, parking lanes, cycleways and sidewalks.
- Generate separate vector paths for carriageway, median, sidewalks, cycleways, parking, lane markings and curb edges.
- Preserve the source centerline as a hidden guide and store generated-road metadata.

Road dimensions are in metres and converted to SVG user units at 96 dpi. The selected centerline must already be drawn at the intended document scale.

## Workflow

1. Import a map or aerial image.
2. Use the Bézier tool (B) to draw an open road centerline.
3. Select exactly that path with the Selector (F1).
4. Open Extensions → Roadcraft → Roadcraft — Road Builder.
5. Configure the cross-section and apply.
6. Edit the generated group and child paths with Inkscape's normal tools.

## Current limitations

- One selected open path per run.
- Supports SVG path commands M/L/H/V/C/S/Q/T and relative variants. Arc commands and multiple subpaths are not supported yet.
- Paths with a non-identity transform attribute are rejected to avoid silently misaligned geometry.
- Junction transitions, roundabouts, traffic signals and automatic lane connections are not yet implemented.
- Automatic raster calibration, symbol-library drag-and-drop and export presets are follow-up milestones.
- Conceptual visualization only; not a traffic simulator or construction-design package.

## Development

Run geometry tests without Inkscape:

    python -m unittest discover -s tests -v

The extension runtime uses Inkscape's bundled inkex package.
