#!/usr/bin/env python3
"""Roadcraft tabbed road-design tools for Inkscape."""

from __future__ import annotations

import inkex

from roadcraft_core import format_level_name


def _road_layer_from_selection(selection):
    for selected in selection.values():
        node = selected
        while node is not None:
            if node.get("data-roadcraft-role") == "designed-roads":
                return node
            node = node.getparent()
    return None


def _validate(lanes, lane_width, level):
    if not 1 <= lanes <= 12:
        raise inkex.AbortExtension("차로 수는 1~12 사이여야 합니다.")
    if not 2.5 <= lane_width <= 5.0:
        raise inkex.AbortExtension("차로 폭은 2.5~5m 사이여야 합니다.")
    if not -30 <= level <= 80:
        raise inkex.AbortExtension("고도는 -30~80m 사이여야 합니다.")


def _road_path(length, shape, curve_offset):
    x0, y0 = 20.0, 20.0
    x1, y1 = x0 + length, y0
    if shape == "curve":
        control_y = y0 - curve_offset
        return (
            f"M {x0:.3f},{y0:.3f} "
            f"C {x0 + length * 0.28:.3f},{control_y:.3f} "
            f"{x0 + length * 0.72:.3f},{control_y:.3f} "
            f"{x1:.3f},{y1:.3f}"
        )
    return f"M {x0:.3f},{y0:.3f} L {x1:.3f},{y1:.3f}"


def _add_markings(layer, path_data, lanes, lane_width):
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


class RoadcraftTools(inkex.EffectExtension):
    def add_arguments(self, pars):
        pars.add_argument("--tab", default="add")
        pars.add_argument("--length", type=float, default=120.0)
        pars.add_argument("--lanes", type=int, default=4)
        pars.add_argument("--lane_width", type=float, default=3.5)
        pars.add_argument("--level", type=float, default=0.0)
        pars.add_argument("--shape", default="straight")
        pars.add_argument("--curve_offset", type=float, default=24.0)
        pars.add_argument("--edit_lanes", type=int, default=4)
        pars.add_argument("--edit_lane_width", type=float, default=3.5)
        pars.add_argument("--edit_level", type=float, default=0.0)

    def _create_road(self):
        length = float(self.options.length)
        lanes = int(self.options.lanes)
        lane_width = float(self.options.lane_width)
        level = float(self.options.level)
        curve_offset = float(self.options.curve_offset)

        if not 10 <= length <= 10000:
            raise inkex.AbortExtension("도로 길이는 10~10000m 사이여야 합니다.")
        _validate(lanes, lane_width, level)
        if not -100 <= curve_offset <= 100:
            raise inkex.AbortExtension("곡선 오프셋은 -100~100m 사이여야 합니다.")

        total_width = lanes * lane_width
        path_data = _road_path(length, self.options.shape, curve_offset)
        layer = inkex.Layer.new(
            f"Roadcraft — Road — {format_level_name(level)}"
        )
        layer.set("data-roadcraft-role", "designed-roads")
        layer.set("data-roadcraft-level-m", f"{level:.3f}")
        layer.set("data-roadcraft-width-m", f"{total_width:.3f}")
        layer.set("data-roadcraft-lane-width-m", f"{lane_width:.3f}")
        layer.set("data-roadcraft-lanes", str(lanes))
        layer.set("data-roadcraft-length-m", f"{length:.3f}")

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
        _add_markings(layer, path_data, lanes, lane_width)
        self.svg.add(layer)
        self.msg(
            f"도로 생성 완료: {length:.1f}m / {lanes}차로 / "
            f"총 폭 {total_width:.1f}m / 고도 {level:.1f}m"
        )

    def _edit_selected_road(self):
        layer = _road_layer_from_selection(self.svg.selection)
        if layer is None:
            raise inkex.AbortExtension(
                "편집할 Roadcraft 도로를 선택하세요. 생성된 도로의 선 또는 레이어를 선택해야 합니다."
            )

        lanes = int(self.options.edit_lanes)
        lane_width = float(self.options.edit_lane_width)
        level = float(self.options.edit_level)
        _validate(lanes, lane_width, level)
        total_width = lanes * lane_width

        casing = None
        surface = None
        for child in list(layer):
            part = child.get("data-roadcraft-part")
            if part == "road-casing":
                casing = child
            elif part == "road-surface":
                surface = child
            elif part == "lane-marking":
                layer.remove(child)

        if casing is None or surface is None:
            raise inkex.AbortExtension(
                "선택한 레이어에서 Roadcraft 도로 구성요소를 찾지 못했습니다."
            )

        casing.style["stroke-width"] = str(total_width + 1.2)
        surface.style["stroke-width"] = str(total_width)
        surface.style["stroke"] = "#555b63" if level == 0 else "#626b78"
        layer.set("data-roadcraft-level-m", f"{level:.3f}")
        layer.set("data-roadcraft-width-m", f"{total_width:.3f}")
        layer.set("data-roadcraft-lane-width-m", f"{lane_width:.3f}")
        layer.set("data-roadcraft-lanes", str(lanes))
        _add_markings(layer, casing.get("d"), lanes, lane_width)
        self.msg(
            f"선택한 도로 수정 완료: {lanes}차로 / 총 폭 {total_width:.1f}m / "
            f"고도 {level:.1f}m"
        )

    def effect(self):
        if self.options.tab == "edit":
            self._edit_selected_road()
        elif self.options.tab == "add":
            self._create_road()
        else:
            self.msg("Roadcraft 탭에서 도로 추가 또는 도로 편집을 선택하세요.")


if __name__ == "__main__":
    RoadcraftTools().run()
