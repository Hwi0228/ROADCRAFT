#!/usr/bin/env python3
"""Create an editable schematic road corridor in the current Inkscape layer."""

from __future__ import annotations

import inkex

from roadcraft_core import format_level_name


class CreateRoadPreset(inkex.EffectExtension):
    def add_arguments(self, pars):
        pars.add_argument("--length", type=float, default=120.0)
        pars.add_argument("--lanes", type=int, default=4)
        pars.add_argument("--lane_width", type=float, default=3.5)
        pars.add_argument("--level", type=float, default=0.0)
        pars.add_argument("--shape", default="straight")
        pars.add_argument("--curve_offset", type=float, default=24.0)

    def effect(self):
        length = float(self.options.length)
        lanes = int(self.options.lanes)
        lane_width = float(self.options.lane_width)
        level = float(self.options.level)
        curve_offset = float(self.options.curve_offset)

        if not 10 <= length <= 10000:
            raise inkex.AbortExtension("Road length must be between 10 and 10000 metres.")
        if not 1 <= lanes <= 12:
            raise inkex.AbortExtension("Lane count must be between 1 and 12.")
        if not 2.5 <= lane_width <= 5.0:
            raise inkex.AbortExtension("Lane width must be between 2.5 and 5 metres.")
        if not -30 <= level <= 80:
            raise inkex.AbortExtension("Elevation must be between -30 and 80 metres.")

        total_width = lanes * lane_width
        # Nominal drafting scale: 1 SVG mm represents 1 ground metre.
        x0, y0 = 20.0, 20.0
        x1, y1 = x0 + length, y0
        if self.options.shape == "curve":
            control_y = y0 - curve_offset
            path_data = (
                f"M {x0:.3f},{y0:.3f} "
                f"C {x0 + length * 0.28:.3f},{control_y:.3f} "
                f"{x0 + length * 0.72:.3f},{control_y:.3f} "
                f"{x1:.3f},{y1:.3f}"
            )
        else:
            path_data = f"M {x0:.3f},{y0:.3f} L {x1:.3f},{y1:.3f}"

        layer = inkex.Layer.new(f"Roadcraft — Designed Roads — {format_level_name(level)}")
        layer.set("data-roadcraft-role", "designed-roads")
        layer.set("data-roadcraft-level-m", f"{level:.3f}")
        layer.set("data-roadcraft-width-m", f"{total_width:.3f}")
        layer.set("data-roadcraft-lanes", str(lanes))

        casing = inkex.PathElement()
        casing.path = inkex.Path(path_data)
        casing.style = {
            "fill": "none",
            "stroke": "#24282d",
            "stroke-width": str(total_width + 1.2),
            "stroke-linecap": "butt",
            "stroke-linejoin": "round",
        }
        casing.set("data-roadcraft-part", "road-casing")
        layer.add(casing)

        surface = inkex.PathElement()
        surface.path = inkex.Path(path_data)
        surface.style = {
            "fill": "none",
            "stroke": "#555b63" if level == 0 else "#626b78",
            "stroke-width": str(total_width),
            "stroke-linecap": "butt",
            "stroke-linejoin": "round",
        }
        surface.set("data-roadcraft-part", "road-surface")
        layer.add(surface)

        # Dashed lane markings are schematic; lane separators are centered
        # symmetrically around the road centreline.
        for index in range(1, lanes):
            offset = (index - lanes / 2) * lane_width
            marking = inkex.PathElement()
            marking.path = inkex.Path(path_data)
            marking.style = {
                "fill": "none",
                "stroke": "#f3f0dc",
                "stroke-width": "0.22",
                "stroke-dasharray": "3,2",
                "stroke-linecap": "butt",
                "stroke-linejoin": "round",
            }
            marking.set("data-roadcraft-part", "lane-marking")
            marking.set("data-roadcraft-lane-boundary", str(index))
            marking.set("transform", f"translate(0,{offset:.3f})")
            layer.add(marking)

        self.svg.add(layer)
        self.msg(
            f"Created a {length:.1f} m road corridor: {lanes} lanes, "
            f"{total_width:.1f} m total width, elevation {level:.1f} m. "
            "Edit the SVG paths with Inkscape's Node tool."
        )


if __name__ == "__main__":
    CreateRoadPreset().run()
