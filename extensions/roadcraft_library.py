#!/usr/bin/env python3
"""Roadcraft — reusable road, intersection and streetscape SVG assets."""

from __future__ import annotations

import inkex

ROAD_PRESETS = {
    "urban_2": ("Urban two-way · 2 lanes", 2, 3.25, 0.0, 0.0),
    "urban_4": ("Urban two-way · 4 lanes", 4, 3.25, 0.0, 0.0),
    "urban_6": ("Urban two-way · 6 lanes", 6, 3.25, 0.0, 0.0),
    "urban_8": ("Urban two-way · 8 lanes", 8, 3.25, 0.0, 0.0),
    "avenue_4": ("Tree-lined avenue · 4 lanes", 4, 3.3, 2.0, 0.0),
    "avenue_6": ("Tree-lined avenue · 6 lanes", 6, 3.3, 2.0, 0.0),
    "boulevard_4": ("Boulevard · 4 lanes + median", 4, 3.4, 3.0, 0.0),
    "boulevard_6": ("Boulevard · 6 lanes + median", 6, 3.4, 3.0, 0.0),
    "oneway_2": ("One-way street · 2 lanes", 2, 3.3, 0.0, 0.0),
    "oneway_3": ("One-way street · 3 lanes", 3, 3.3, 0.0, 0.0),
    "oneway_4": ("One-way street · 4 lanes", 4, 3.3, 0.0, 0.0),
    "highway_2": ("Expressway · 2 lanes", 2, 3.6, 2.0, 0.0),
    "highway_4": ("Expressway · 4 lanes", 4, 3.6, 3.0, 0.0),
    "highway_6": ("Expressway · 6 lanes", 6, 3.6, 3.0, 0.0),
    "highway_8": ("Expressway · 8 lanes", 8, 3.6, 3.5, 0.0),
    "rural_2": ("Rural road · 2 lanes", 2, 3.0, 0.0, 0.0),
    "rural_3": ("Rural road · 3 lanes", 3, 3.0, 0.0, 0.0),
    "residential_2": ("Residential street · 2 lanes", 2, 2.9, 1.5, 0.0),
    "residential_4": ("Residential street · 4 lanes", 4, 3.0, 1.5, 0.0),
    "bike_1": ("Protected cycleway · 1 direction", 1, 2.0, 0.0, 1.5),
    "bike_2": ("Two-way cycleway", 2, 1.8, 0.0, 1.5),
    "bus_1": ("Dedicated bus lane", 1, 3.5, 0.0, 0.0),
    "bus_2": ("Two-way bus corridor", 2, 3.5, 0.0, 0.0),
    "parking_2": ("Street with parking · 2 lanes", 2, 3.1, 2.2, 0.0),
    "parking_4": ("Street with parking · 4 lanes", 4, 3.1, 2.2, 0.0),
    "transit_4": ("Transit boulevard · 4 lanes", 4, 3.2, 2.0, 3.2),
    "transit_6": ("Transit boulevard · 6 lanes", 6, 3.2, 2.0, 3.2),
    "shared_1": ("Shared space · low speed", 1, 5.0, 1.0, 0.0),
    "pedestrian_1": ("Pedestrian street", 1, 4.0, 1.5, 0.0),
    "trail_1": ("Multi-use path", 1, 3.0, 0.0, 0.0),
    "trail_2": ("Separated walking + cycling path", 2, 2.0, 0.0, 0.0),
    "ramp_1": ("Single-lane ramp", 1, 4.0, 0.0, 0.0),
    "ramp_2": ("Two-lane ramp", 2, 4.0, 0.0, 0.0),
    "turn_3": ("Urban street with turn lane", 3, 3.2, 0.0, 0.0),
    "turn_5": ("Arterial with turn lanes", 5, 3.25, 0.0, 0.0),
    "median_4": ("Divided arterial · 4 lanes", 4, 3.3, 2.5, 0.0),
    "median_6": ("Divided arterial · 6 lanes", 6, 3.3, 3.0, 0.0),
    "highway_10": ("Major highway · 10 lanes", 10, 3.6, 4.0, 0.0),
    "downtown_2": ("Downtown street · 2 lanes", 2, 3.0, 2.5, 0.0),
    "downtown_4": ("Downtown street · 4 lanes", 4, 3.0, 2.5, 0.0),
}

INTERSECTIONS = {
    "cross": "Four-way intersection",
    "tee": "T-intersection",
    "offset": "Offset intersection",
    "x_large": "Large signalized intersection",
    "slip": "Intersection with slip lanes",
    "diamond": "Diamond interchange",
    "diverging": "Diverging diamond interchange",
    "partial_clover": "Partial cloverleaf interchange",
}
ROUNDABOUTS = {
    "mini": (12, 5, "Mini roundabout"),
    "single": (18, 6, "Single-lane roundabout"),
    "double": (24, 7, "Two-lane roundabout"),
    "turbo": (25, 8, "Turbo roundabout"),
    "compact": (14, 6, "Compact roundabout"),
    "large": (32, 9, "Large roundabout"),
    "custom": (20, 7, "Custom multi-lane roundabout"),
}


def _group(label):
    g = inkex.Group()
    g.label = label
    g.set("data-roadcraft-asset", "true")
    return g


def _rect(parent, x, y, width, height, fill, label=None, stroke="none", sw=0):
    el = inkex.Rectangle()
    el.set("x", str(x))
    el.set("y", str(y))
    el.set("width", str(max(width, 0.05)))
    el.set("height", str(max(height, 0.05)))
    el.style = {"fill": fill, "stroke": stroke, "stroke-width": str(sw)}
    if label:
        el.label = label
    parent.add(el)
    return el


def _circle(parent, cx, cy, radius, fill, stroke="none", sw=0):
    el = inkex.Circle()
    el.set("cx", str(cx))
    el.set("cy", str(cy))
    el.set("r", str(radius))
    el.style = {"fill": fill, "stroke": stroke, "stroke-width": str(sw)}
    parent.add(el)
    return el


def _line(parent, x1, y1, x2, y2, color="#f5f1df", width=0.18, dash=None):
    el = inkex.PathElement()
    el.path = inkex.Path(f"M {x1},{y1} L {x2},{y2}")
    style = {"fill": "none", "stroke": color, "stroke-width": str(width)}
    if dash:
        style["stroke-dasharray"] = dash
    el.style = style
    parent.add(el)
    return el


def _road_surface(parent, x, y, w, h, label="Road surface"):
    _rect(parent, x, y, w, h, "#555b61", label, "#30363b", 0.35)


def add_road(parent, preset_id, length=100.0, lane_width_override=0.0):
    if preset_id not in ROAD_PRESETS:
        raise ValueError("Unknown road preset")
    label, lanes, lane_width, median, transit = ROAD_PRESETS[preset_id]
    if lane_width_override > 0:
        lane_width = lane_width_override
    if not 10 <= length <= 2000:
        raise ValueError("Road length must be between 10 and 2000 m")
    lane_total = lanes * lane_width
    extra = median + transit + (2.0 if "bike" in preset_id or "trail" in preset_id else 0.0)
    total = lane_total + extra + 2.0
    g = _group(label)
    g.set("data-roadcraft-type", "road")
    g.set("data-roadcraft-preset", preset_id)
    g.set("data-roadcraft-length-m", str(length))
    g.set("data-roadcraft-lanes", str(lanes))
    g.set("data-roadcraft-lane-width-m", str(lane_width))
    _road_surface(g, 0, -total / 2, length, total)
    lane_y = -lane_total / 2
    for i in range(1, lanes):
        _line(g, 0, lane_y + i * lane_width, length, lane_y + i * lane_width,
              "#f5f1df", 0.16, "2,1.5")
    if median:
        _rect(g, 0, -median / 2, length, median, "#b6b0a1", "Median")
        _line(g, 0, 0, length, 0, "#d8d1bd", 0.12, "1,1")
    if transit:
        _rect(g, 0, lane_total / 2 + median / 2, length, transit, "#a85d48", "Transit lane")
        _line(g, 0, lane_total / 2 + median / 2 + transit / 2, length,
              lane_total / 2 + median / 2 + transit / 2, "#f3d7a0", 0.2, "3,2")
    if "bike" in preset_id or "trail" in preset_id:
        _rect(g, 0, total / 2 - 1.6, length, 1.4, "#397c73", "Cycle / trail path")
        _line(g, 0, total / 2 - 0.9, length, total / 2 - 0.9, "#e8f0e9", 0.12, "2,2")
    if median == 0 and lanes > 1:
        _line(g, 0, 0, length, 0, "#f0e2b6", 0.22)
    return g


def add_intersection(parent, kind):
    if kind not in INTERSECTIONS:
        raise ValueError("Unknown intersection preset")
    g = _group(INTERSECTIONS[kind])
    g.set("data-roadcraft-type", "intersection")
    g.set("data-roadcraft-preset", kind)
    width = 14 if kind in ("diamond", "diverging", "partial_clover") else 12
    _road_surface(g, -width / 2, -width / 2, width, width)
    _road_surface(g, -35, -4, 70, 8)
    _road_surface(g, -4, -35, 8, 70)
    if kind in ("tee", "offset"):
        _rect(g, -4, -35, 8, 31, "#555b61", "Approach")
        if kind == "offset":
            _rect(g, 7, -4, 8, 34, "#555b61", "Offset approach")
    if kind in ("diamond", "diverging", "partial_clover"):
        _rect(g, -22, -18, 44, 36, "#555b61", "Interchange paved area")
        _rect(g, -18, -1.2, 36, 2.4, "#b6b0a1", "Median")
        for sign in (-1, 1):
            _line(g, sign * 5, -18, sign * 22, -34, "#555b61", 4.0)
            _line(g, sign * 5, 18, sign * 22, 34, "#555b61", 4.0)
        if kind == "diverging":
            _rect(g, -5, -18, 10, 36, "#b6b0a1", "Diverging median")
    if kind == "slip":
        _line(g, 4, 4, 25, 25, "#555b61", 4.0)
        _line(g, -4, -4, -25, -25, "#555b61", 4.0)
    _crosswalk(g, -5, -5, 10, 1.8, vertical=False)
    _crosswalk(g, -5, 5, 10, 1.8, vertical=False)
    _crosswalk(g, -5, -5, 1.8, 10, vertical=True)
    _crosswalk(g, 5, -5, 1.8, 10, vertical=True)
    return g


def _crosswalk(parent, x, y, width, height, vertical=False):
    count = 7
    for i in range(count):
        if vertical:
            _rect(parent, x + i * width / count, y, width / (count * 2), height, "#f7f5ec")
        else:
            _rect(parent, x, y + i * height / count, width, height / (count * 2), "#f7f5ec")


def add_roundabout(parent, preset_id):
    if preset_id not in ROUNDABOUTS:
        raise ValueError("Unknown roundabout preset")
    radius, lanes, label = ROUNDABOUTS[preset_id]
    g = _group(label)
    g.set("data-roadcraft-type", "roundabout")
    g.set("data-roadcraft-preset", preset_id)
    outer = radius + lanes * 3.4 + 3
    _circle(g, 0, 0, outer, "#555b61", "#30363b", 0.35)
    _circle(g, 0, 0, radius + lanes * 3.4, "#b6b0a1")
    _circle(g, 0, 0, radius, "#66815f", "#e0d6b7", 0.3)
    _circle(g, 0, 0, max(radius - 2, 1), "#78966c")
    for r in range(1, lanes):
        _circle(g, 0, 0, radius + r * 3.4, "none", "#f5f1df", 0.16)
    for angle in (0, 90, 180, 270):
        g2 = inkex.Group()
        g2.transform.add_rotate(angle)
        _road_surface(g2, outer - 2, -4, 32, 8)
        _rect(g2, outer + 5, -4.2, 2.2, 8.4, "#b6b0a1", "Splitter island")
        g.add(g2)
    return g


def add_marking(parent, kind):
    g = _group(kind.replace("_", " ").title())
    g.set("data-roadcraft-type", "marking")
    g.set("data-roadcraft-preset", kind)
    if kind == "crosswalk":
        for i in range(8):
            _rect(g, i * 1.6, 0, 0.9, 6, "#f7f5ec")
    elif kind == "stop_line":
        _rect(g, 0, 0, 10, 0.35, "#f7f5ec")
    elif kind == "bike_symbol":
        _circle(g, 1.5, 3, 1.2, "none", "#e9f3ec", 0.3)
        _circle(g, 6.5, 3, 1.2, "none", "#e9f3ec", 0.3)
        _line(g, 1.5, 3, 4, 0.5, "#e9f3ec", 0.3)
        _line(g, 4, 0.5, 6.5, 3, "#e9f3ec", 0.3)
    elif kind in ("straight_arrow", "left_arrow", "right_arrow"):
        direction = "M 0,3 L 7,3 M 4,0 L 7,3 L 4,6"
        if kind == "left_arrow":
            direction = "M 7,3 L 0,3 M 3,0 L 0,3 L 3,6"
        if kind == "right_arrow":
            direction = "M 0,3 L 7,3 M 4,0 L 7,3 L 4,6"
        p = inkex.PathElement()
        p.path = inkex.Path(direction)
        p.style = {"fill": "none", "stroke": "#f7f5ec", "stroke-width": "0.6"}
        g.add(p)
    elif kind == "lane_dash":
        for i in range(4):
            _rect(g, i * 3, 0, 1.8, 0.18, "#f7f5ec")
    return g


def add_vehicle(parent, kind):
    g = _group(kind.title() + " vehicle symbol")
    g.set("data-roadcraft-type", "vehicle")
    g.set("data-roadcraft-preset", kind)
    dimensions = {"car": (4.4, 2.0), "bus": (10.5, 2.6), "truck": (8.0, 2.6), "bike": (2.2, 0.8)}
    w, h = dimensions.get(kind, dimensions["car"])
    _rect(g, 0, -h / 2, w, h, "#d6d9d8", "Vehicle", "#30363b", 0.2)
    _rect(g, w * 0.28, -h * 0.34, w * 0.44, h * 0.68, "#7da1ae")
    _circle(g, w * 0.25, h / 2, h * 0.18, "#20252a")
    _circle(g, w * 0.75, h / 2, h * 0.18, "#20252a")
    return g


def apply_scale(document, measured_mm, real_m):
    if measured_mm <= 0 or real_m <= 0:
        raise ValueError("Measured distance and real distance must be positive")
    scale = real_m / measured_mm
    root = document.getroot()
    root.set("data-roadcraft-scale-m-per-mm", f"{scale:.9f}")
    root.set("data-roadcraft-scale-reference-mm", f"{measured_mm:.3f}")
    root.set("data-roadcraft-scale-reference-m", f"{real_m:.3f}")
    return scale
