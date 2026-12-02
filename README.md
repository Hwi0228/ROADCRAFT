# Roadcraft — Visual Road Design Studio

Roadcraft is a browser-based visual editor for conceptual road-network and interchange design.

## Run

Open `index.html` in a modern browser. No server, account, package installation, or build step is required.

## Current editor

- SVG-based drafting canvas with a visible grid
- Draw straight and smoothed road centerlines by clicking; double-click to finish
- Snap new control points to nearby existing road vertices
- Select a road and edit direction, lane count, lane width, sidewalk width, and median width
- Place schematic roundabout and cloverleaf interchange layouts
- Zoom the canvas and export the current drawing as an editable SVG

## Limitations

This is an early visual prototype. Snapping currently targets existing vertices only. Road geometry is represented as centerline strokes rather than fully constructed lane polygons. Junction presets are schematic plan-view illustrations; ramps are not independently editable and bridge elevations, weaving analysis, traffic simulation, and engineering validation are not implemented. The current session is local to the browser tab and is not automatically saved.

Roadcraft is intended for conceptual visualization and experimentation, not construction documentation or statutory road-design verification.

Co-authored-by: ChatGPT <noreply@openai.com>
