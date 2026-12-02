"""Road-network geometry primitives for Roadcraft.

All coordinates are SVG user units. These helpers are intentionally pure Python
so they can be tested without launching Inkscape.
"""
from __future__ import annotations

import math
from typing import Iterable, Sequence

Point = tuple[float, float]


def _distance(a: Point, b: Point) -> float:
    return math.hypot(b[0] - a[0], b[1] - a[1])


def _lerp(a: Point, b: Point, t: float) -> Point:
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def _project(point: Point, a: Point, b: Point) -> tuple[Point, float]:
    dx, dy = b[0] - a[0], b[1] - a[1]
    denom = dx * dx + dy * dy
    t = 0.0 if denom == 0 else max(0.0, min(1.0, ((point[0]-a[0])*dx + (point[1]-a[1])*dy) / denom))
    return _lerp(a, b, t), t


def snap_point(point: Point, paths: Iterable[Sequence[Point]], tolerance: float) -> dict:
    """Snap to the nearest path vertex or segment; leave unchanged outside tolerance."""
    if tolerance < 0:
        raise ValueError("스냅 허용 거리는 0 이상이어야 합니다.")
    best = None
    for path_index, path in enumerate(paths):
        if not path:
            continue
        for vertex_index, vertex in enumerate(path):
            d = _distance(point, vertex)
            if best is None or d < best["distance"]:
                best = {"point": vertex, "distance": d, "kind": "vertex",
                        "path_index": path_index, "segment_index": max(0, vertex_index-1)}
        for segment_index, (a, b) in enumerate(zip(path, path[1:])):
            projected, t = _project(point, a, b)
            d = _distance(point, projected)
            if best is None or d < best["distance"]:
                best = {"point": projected, "distance": d, "kind": "segment",
                        "path_index": path_index, "segment_index": segment_index, "t": t}
    if best is None or best["distance"] > tolerance:
        return {"point": point, "snapped": False, "distance": None if best is None else best["distance"]}
    return {**best, "snapped": True}


def smooth_polyline(points: Sequence[Point], samples_per_segment: int = 8, tension: float = 0.5) -> list[Point]:
    """Create a smooth Catmull-Rom curve through the supplied control points."""
    if len(points) < 2:
        raise ValueError("곡선 보정에는 점이 두 개 이상 필요합니다.")
    if samples_per_segment < 2:
        raise ValueError("구간별 샘플 수는 2 이상이어야 합니다.")
    if not 0.0 <= tension <= 1.0:
        raise ValueError("곡선 강도는 0~1 범위여야 합니다.")
    if len(points) == 2:
        return [points[0], points[1]]
    result = [points[0]]
    for i in range(len(points)-1):
        p0 = points[max(0, i-1)]
        p1 = points[i]
        p2 = points[i+1]
        p3 = points[min(len(points)-1, i+2)]
        for step in range(1, samples_per_segment+1):
            t = step / samples_per_segment
            t2, t3 = t*t, t*t*t
            # Tangents are scaled by tension; zero tension approaches linear interpolation.
            m1 = ((p2[0]-p0[0])*tension, (p2[1]-p0[1])*tension)
            m2 = ((p3[0]-p1[0])*tension, (p3[1]-p1[1])*tension)
            h00, h10 = 2*t3-3*t2+1, t3-2*t2+t
            h01, h11 = -2*t3+3*t2, t3-t2
            result.append((h00*p1[0]+h10*m1[0]+h01*p2[0]+h11*m2[0],
                           h00*p1[1]+h10*m1[1]+h01*p2[1]+h11*m2[1]))
    return result


def _path(points: Sequence[Point], close: bool = False) -> str:
    if not points:
        return ""
    data = "M " + " L ".join(f"{x:.3f},{y:.3f}" for x, y in points)
    return data + (" Z" if close else "")


def _circle(cx: float, cy: float, radius: float, steps: int = 96) -> list[Point]:
    return [(cx + radius*math.cos(2*math.pi*i/steps),
             cy + radius*math.sin(2*math.pi*i/steps)) for i in range(steps)]


def _annulus(cx: float, cy: float, outer: float, inner: float, steps: int = 96) -> str:
    a, b = _circle(cx, cy, outer, steps), list(reversed(_circle(cx, cy, inner, steps)))
    return _path(a, True) + " " + _path(b, True)


def build_roundabout(cx: float, cy: float, outer_radius: float = 180.0,
                     island_radius: float = 65.0, approach_width: float = 54.0,
                     arms: int = 4, samples: int = 32) -> dict:
    """Return editable SVG shapes for a conceptual roundabout and its approach arms."""
    if outer_radius <= island_radius or island_radius <= 0 or approach_width <= 0:
        raise ValueError("회전교차로 반경과 접근로 폭 설정이 올바르지 않습니다.")
    if not 3 <= arms <= 8:
        raise ValueError("접근로 개수는 3~8개여야 합니다.")
    shapes = [{"role": "circulating-road", "d": _annulus(cx, cy, outer_radius, island_radius, samples*3),
               "fill": "#4b5055", "stroke": "#30363b", "label": "Circulating carriageway"},
              {"role": "central-island", "d": _path(_circle(cx, cy, island_radius, samples*3), True),
               "fill": "#a8aa91", "stroke": "#777b70", "label": "Central island"}]
    half = approach_width/2
    for i in range(arms):
        angle = 2*math.pi*i/arms
        ux, uy = math.cos(angle), math.sin(angle)
        nx, ny = -uy, ux
        start_r, end_r = outer_radius*0.78, outer_radius*2.0
        p1 = (cx+ux*start_r+nx*half, cy+uy*start_r+ny*half)
        p2 = (cx+ux*end_r+nx*half, cy+uy*end_r+ny*half)
        p3 = (cx+ux*end_r-nx*half, cy+uy*end_r-ny*half)
        p4 = (cx+ux*start_r-nx*half, cy+uy*start_r-ny*half)
        shapes.append({"role": "approach-road", "d": _path([p1,p2,p3,p4], True),
                       "fill": "#4b5055", "stroke": "#30363b", "label": f"Approach {i+1}"})
    return {"type": "roundabout", "shapes": shapes, "center": (cx, cy),
            "outer_radius": outer_radius, "island_radius": island_radius, "arms": arms}


def _cubic(p0: Point, p1: Point, p2: Point, p3: Point, steps: int) -> list[Point]:
    out = []
    for i in range(steps+1):
        t = i/steps
        u = 1-t
        out.append((u**3*p0[0]+3*u*u*t*p1[0]+3*u*t*t*p2[0]+t**3*p3[0],
                    u**3*p0[1]+3*u*u*t*p1[1]+3*u*t*t*p2[1]+t**3*p3[1]))
    return out


def build_cloverleaf(cx: float, cy: float, mainline_length: float = 900.0,
                     mainline_width: float = 72.0, ramp_width: float = 22.0,
                     loop_radius: float = 145.0, samples: int = 48) -> dict:
    """Create a schematic four-loop cloverleaf interchange as editable SVG paths."""
    if min(mainline_length, mainline_width, ramp_width, loop_radius) <= 0:
        raise ValueError("인터체인지 치수는 모두 0보다 커야 합니다.")
    half = mainline_width/2
    shapes = [
        {"role": "mainline", "d": _path([(cx-mainline_length/2,cy-half),(cx+mainline_length/2,cy-half),
                                          (cx+mainline_length/2,cy+half),(cx-mainline_length/2,cy+half)], True),
         "fill": "#4b5055", "stroke": "#30363b", "label": "East-west mainline"},
        {"role": "mainline", "d": _path([(cx-half,cy-mainline_length/2),(cx+half,cy-mainline_length/2),
                                          (cx+half,cy+mainline_length/2),(cx-half,cy+mainline_length/2)], True),
         "fill": "#4b5055", "stroke": "#30363b", "label": "North-south mainline"}
    ]
    # Four loop ramps. Each loop is represented by a smooth cubic centerline and a
    # visual corridor; callers can offset/rebuild it at the chosen ramp width.
    offsets = [(-1,-1),(1,-1),(1,1),(-1,1)]
    for index, (sx, sy) in enumerate(offsets):
        radius = loop_radius
        start = (cx+sx*half, cy+sy*(half+radius))
        end = (cx+sx*(half+radius), cy+sy*half)
        c1 = (cx+sx*(half+radius*1.15), cy+sy*(half+radius))
        c2 = (cx+sx*(half+radius), cy+sy*(half+radius*1.15))
        centerline = _cubic(start, c1, c2, end, samples)
        # Build a stable polygonal ribbon around the sampled curve.
        left, right = [], []
        for j, p in enumerate(centerline):
            a, b = centerline[max(0,j-1)], centerline[min(len(centerline)-1,j+1)]
            length = max(1e-9, _distance(a,b))
            nx, ny = -(b[1]-a[1])/length, (b[0]-a[0])/length
            left.append((p[0]+nx*ramp_width/2,p[1]+ny*ramp_width/2))
            right.append((p[0]-nx*ramp_width/2,p[1]-ny*ramp_width/2))
        shapes.append({"role": "cloverleaf-ramp", "d": _path(left+list(reversed(right)), True),
                       "fill": "#555b61", "stroke": "#30363b", "label": f"Loop ramp {index+1}"})
    return {"type": "cloverleaf", "shapes": shapes, "center": (cx, cy),
            "loop_radius": loop_radius, "ramp_width": ramp_width}
