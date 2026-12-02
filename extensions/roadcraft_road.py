#!/usr/bin/env python3
"""Roadcraft's preset-based street design extension for Inkscape."""

from __future__ import annotations

import inkex

from roadcraft_core import format_level_name
from roadcraft_library import (
    ROAD_PRESETS, INTERSECTIONS, ROUNDABOUTS,
    add_road, add_intersection, add_roundabout, add_marking, add_vehicle,
    apply_scale,
)


class RoadcraftTools(inkex.EffectExtension):
    def add_arguments(self, pars):
        pars.add_argument("--tab", default="roads")
        pars.add_argument("--road_preset", default="urban_4")
        pars.add_argument("--road_length", type=float, default=100.0)
        pars.add_argument("--lane_width_override", type=float, default=0.0)
        pars.add_argument("--intersection_preset", default="cross")
        pars.add_argument("--roundabout_preset", default="single")
        pars.add_argument("--marking_preset", default="crosswalk")
        pars.add_argument("--object_preset", default="car")
        pars.add_argument("--scale_measured_mm", type=float, default=100.0)
        pars.add_argument("--scale_real_m", type=float, default=100.0)
        pars.add_argument("--place_x", type=float, default=0.0)
        pars.add_argument("--place_y", type=float, default=0.0)

    def _place(self, asset, label):
        root = self.svg.getroot()
        metres_per_mm = float(root.get("data-roadcraft-scale-m-per-mm", "1"))
        mm_per_metre = 1.0 / metres_per_mm if metres_per_mm > 0 else 1.0
        asset.set(
            "transform",
            f"translate({self.options.place_x},{self.options.place_y}) scale({mm_per_metre})",
        )
        asset.label = label
        self.svg.get_current_layer().add(asset)

    def effect(self):
        tab = self.options.tab
        try:
            if tab == "roads":
                asset = add_road(
                    self.svg, self.options.road_preset,
                    self.options.road_length, self.options.lane_width_override
                )
                self._place(asset, ROAD_PRESETS[self.options.road_preset][0])
                self.msg("도로 프리셋을 추가했습니다. 노드 도구와 선택 도구로 자유롭게 편집할 수 있습니다.")
            elif tab == "intersections":
                asset = add_intersection(self.svg, self.options.intersection_preset)
                self._place(asset, INTERSECTIONS[self.options.intersection_preset])
                self.msg("교차로 프리셋을 추가했습니다.")
            elif tab == "roundabouts":
                asset = add_roundabout(self.svg, self.options.roundabout_preset)
                self._place(asset, ROUNDABOUTS[self.options.roundabout_preset][2])
                self.msg("회전교차로 프리셋을 추가했습니다.")
            elif tab == "markings":
                asset = add_marking(self.svg, self.options.marking_preset)
                self._place(asset, self.options.marking_preset.replace("_", " ").title())
                self.msg("노면 표시를 추가했습니다.")
            elif tab == "objects":
                asset = add_vehicle(self.svg, self.options.object_preset)
                self._place(asset, self.options.object_preset.title())
                self.msg("도로 주변 요소를 추가했습니다.")
            elif tab == "scale":
                scale = apply_scale(
                    self.svg, self.options.scale_measured_mm, self.options.scale_real_m
                )
                self.msg(
                    f"문서 스케일 메타데이터를 설정했습니다: "
                    f"1 SVG mm = {scale:.4f}m. 배경 이미지 자체 크기는 변경하지 않았습니다."
                )
        except (ValueError, KeyError) as exc:
            raise inkex.AbortExtension(str(exc)) from exc


if __name__ == "__main__":
    RoadcraftTools().run()
