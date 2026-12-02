"""Shared, dependency-free geometry helpers for Roadcraft extensions."""

from __future__ import annotations

import math


def parse_bbox(value: str) -> tuple[float, float, float, float]:
    """Parse a WGS84 bbox in west,south,east,north order."""
    try:
        parts = [float(part.strip()) for part in value.split(",")]
    except (AttributeError, TypeError, ValueError):
        raise ValueError(
            "Bounding box must contain four decimal values: west,south,east,north."
        )
    if len(parts) != 4:
        raise ValueError(
            "Bounding box must contain four decimal values: west,south,east,north."
        )
    west, south, east, north = parts
    if not (-180 <= west <= 180 and -180 <= east <= 180):
        raise ValueError("Longitude values must be between -180 and 180.")
    if not (-90 <= south <= 90 and -90 <= north <= 90):
        raise ValueError("Latitude values must be between -90 and 90.")
    if west >= east or south >= north:
        raise ValueError("Bounding box must have west < east and south < north.")
    if east - west > 0.15 or north - south > 0.15:
        raise ValueError(
            "MVP import is limited to 0.15° per side to avoid oversized Overpass requests."
        )
    return west, south, east, north


def project_lonlat(
    longitude: float,
    latitude: float,
    bbox: tuple[float, float, float, float],
) -> tuple[float, float]:
    """Project WGS84 coordinates to local SVG millimetres at nominal 1:1000."""
    west, south, east, north = bbox
    center_lon = (west + east) / 2.0
    center_lat = (south + north) / 2.0
    metres_per_degree_lat = 111_320.0
    metres_per_degree_lon = metres_per_degree_lat * math.cos(math.radians(center_lat))
    x_mm = (longitude - center_lon) * metres_per_degree_lon
    y_mm = (center_lat - latitude) * metres_per_degree_lat
    return x_mm, y_mm


def bbox_dimensions_mm(
    bbox: tuple[float, float, float, float],
) -> tuple[float, float]:
    west, south, east, north = bbox
    center_lat = (south + north) / 2.0
    width = (east - west) * 111_320.0 * math.cos(math.radians(center_lat))
    height = (north - south) * 111_320.0
    return width, height


def format_level_name(level_m: float) -> str:
    if level_m > 0:
        return f"Z +{level_m:.1f} m"
    return f"Z {level_m:.1f} m"
