#!/usr/bin/env python3
"""Inkscape UI for Roadcraft roundabout and cloverleaf geometry."""
from __future__ import annotations

import inkex
from roadcraft_network import build_roundabout, build_cloverleaf


class RoadcraftJunction(inkex.EffectExtension):
    def add_arguments(self, pars):
        pars.add_argument("--design", default="roundabout")
        pars.add_argument("--center_x", type=float, default=0.0)
        pars.add_argument("--center_y", type=float, default=0.0)
        pars.add_argument("--outer_radius", type=float, default=180.0)
        pars.add_argument("--island_radius", type=float, default=65.0)
        pars.add_argument("--approach_width", type=float, default=54.0)
        pars.add_argument("--arms", type=int, default=4)
        pars.add_argument("--mainline_length", type=float, default=900.0)
        pars.add_argument("--mainline_width", type=float, default=72.0)
        pars.add_argument("--ramp_width", type=float, default=22.0)
        pars.add_argument("--loop_radius", type=float, default=145.0)

    def effect(self):
        x, y = self.options.center_x, self.options.center_y
        try:
            if self.options.design == "roundabout":
                result = build_roundabout(x, y, self.options.outer_radius,
                                          self.options.island_radius,
                                          self.options.approach_width,
                                          self.options.arms)
            elif self.options.design == "cloverleaf":
                result = build_cloverleaf(x, y, self.options.mainline_length,
                                          self.options.mainline_width,
                                          self.options.ramp_width,
                                          self.options.loop_radius)
            else:
                raise ValueError("지원하지 않는 설계 유형입니다.")
        except ValueError as exc:
            raise inkex.AbortExtension(str(exc)) from exc

        group = inkex.Group()
        group.label = f"Roadcraft · {result['type']}"
        group.set("data-roadcraft-generated", result["type"])
        for shape in result["shapes"]:
            element = inkex.PathElement()
            element.path = inkex.Path(shape["d"])
            element.style = {
                "fill": shape["fill"],
                "stroke": shape["stroke"],
                "stroke-width": "1.5",
                "stroke-linejoin": "round",
                "fill-rule": "nonzero",
            }
            element.label = shape["label"]
            element.set("data-roadcraft-role", shape["role"])
            group.add(element)
        self.svg.get_current_layer().add(group)
        self.msg(f"{result['type']} 설계 형상 {len(result['shapes'])}개 생성 완료")


if __name__ == "__main__":
    RoadcraftJunction().run()
