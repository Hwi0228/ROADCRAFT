# Roadcraft

Roadcraft is a visual road-network design project. The repository contains an Inkscape prototype and a browser-based editor.

## Web editor (new)

Open `index.html` directly in a modern browser, or publish the repository root with GitHub Pages.

- Visual SVG canvas with pan/zoom and a drafting grid
- Draw straight or smoothed road centerlines by clicking points; double-click to finish
- Snap new points to existing road vertices
- Select roads and edit direction, lane count, lane width, sidewalks and median width
- Place conceptual roundabout and cloverleaf interchange layouts
- Export the current canvas as an editable SVG file
- Runs locally in the browser; no account, server or build step required

The web editor is an early visual prototype. Roundabout and cloverleaf presets are schematic plan-view layouts; the interchange does not yet model bridge elevations, ramp weaving, or connected ramp editing. Road snapping currently targets existing vertices, not arbitrary points along segments. Browser storage/autosave and undo for all preset geometry are follow-up work.

## Inkscape prototype

The `extensions/` directory retains the original Python/inkex extension prototype for path-based road generation and conceptual junction geometry.

Run the geometry tests with:

    python -m unittest discover -s tests -v

## Scope

Roadcraft is for conceptual street and interchange drafting, not traffic simulation, statutory design verification, or construction documentation.

Co-authored-by: ChatGPT <noreply@openai.com>
