#!/usr/bin/env python3
"""Import OSM highway ways into the current Inkscape document."""

from __future__ import annotations

import base64
import json
import mimetypes
import ssl
import urllib.parse
import urllib.request
from pathlib import Path

import inkex

from roadcraft_core import bbox_dimensions_mm, parse_bbox, project_lonlat


OVERPASS_URL = "https://overpass-api.de/api/interpreter"
USER_AGENT = "Roadcraft-Inkscape-Extension/0.1 (OSM data import)"


def _build_ssl_context():
    """Build a verified TLS context, preferring certifi when installed."""
    try:
        import certifi
    except ImportError:
        return ssl.create_default_context()
    return ssl.create_default_context(cafile=certifi.where())


class ImportOSMRoads(inkex.EffectExtension):
    def add_arguments(self, pars):
        pars.add_argument("--bbox", default="127.0000,37.5000,127.0100,37.5070")
        pars.add_argument("--background_image", default="")
        pars.add_argument("--include_background", type=inkex.Boolean, default=False)

    def _query_overpass(self, bbox):
        west, south, east, north = bbox
        query = (
            '[out:json][timeout:30];'
            f'way["highway"]({south},{west},{north},{east});'
            "out body geom;"
        )
        request = urllib.request.Request(
            OVERPASS_URL,
            data=urllib.parse.urlencode({"data": query}).encode("utf-8"),
            headers={
                "User-Agent": USER_AGENT,
                "Content-Type": "application/x-www-form-urlencoded",
            },
            method="POST",
        )
        with urllib.request.urlopen(
            request, timeout=45, context=_build_ssl_context()
        ) as response:
            payload = json.loads(response.read().decode("utf-8"))
        return payload.get("elements", [])

    def _add_background(self, bbox, width_mm, height_mm):
        image_path = Path(self.options.background_image).expanduser()
        if not image_path.is_file():
            raise inkex.AbortExtension(
                "The raster reference image path does not exist or is not a file."
            )

        mime_type, _ = mimetypes.guess_type(str(image_path))
        if mime_type not in {"image/png", "image/jpeg", "image/webp"}:
            raise inkex.AbortExtension("Use a PNG, JPEG, or WebP reference image.")

        encoded = base64.b64encode(image_path.read_bytes()).decode("ascii")
        image = inkex.Image()
        # Imported OSM coordinates are centred around (0, 0), so the raster
        # extent must use the same centred coordinate frame.
        image.set("x", f"{-width_mm / 2.0:.3f}")
        image.set("y", f"{-height_mm / 2.0:.3f}")
        image.set("width", f"{width_mm:.3f}")
        image.set("height", f"{height_mm:.3f}")
        image.set("href", f"data:{mime_type};base64,{encoded}")
        image.set("preserveAspectRatio", "none")
        image.style = {"opacity": "0.72"}
        layer = inkex.Layer.new("Roadcraft — Raster Reference")
        layer.set("data-roadcraft-role", "raster-reference")
        layer.add(image)
        self.svg.add(layer)

    def effect(self):
        try:
            bbox = parse_bbox(self.options.bbox)
        except ValueError as exc:
            raise inkex.AbortExtension(str(exc))

        width_mm, height_mm = bbox_dimensions_mm(bbox)
        if width_mm <= 0 or height_mm <= 0:
            raise inkex.AbortExtension("The selected bounding box is too small.")

        if self.options.include_background:
            if not self.options.background_image.strip():
                raise inkex.AbortExtension(
                    "Select a raster reference image or disable the image option."
                )
            try:
                self._add_background(bbox, width_mm, height_mm)
            except OSError as exc:
                raise inkex.AbortExtension(f"Could not read the reference image: {exc}")

        try:
            elements = self._query_overpass(bbox)
        except Exception as exc:
            raise inkex.AbortExtension(
                "OSM download failed. Check the bounding box and network, then retry. "
                "If this is an SSL certificate verification error, install/update "
                "'certifi' in the Python environment used by Inkscape, or update "
                "the operating system CA certificates. TLS verification remains enabled. "
                f"Details: {exc}"
            )

        layer = inkex.Layer.new("Roadcraft — Existing OSM Roads")
        layer.set("data-roadcraft-role", "osm-roads")
        layer.set("data-roadcraft-bbox", ",".join(map(str, bbox)))
        count = 0

        for element in elements:
            if element.get("type") != "way":
                continue
            geometry = element.get("geometry") or []
            if len(geometry) < 2:
                continue

            coords = []
            for point in geometry:
                x, y = project_lonlat(
                    float(point["lon"]),
                    float(point["lat"]),
                    bbox,
                )
                coords.append((x, y))

            path_data = "M " + " L ".join(
                f"{x:.3f},{y:.3f}" for x, y in coords
            )
            tags = element.get("tags") or {}
            highway = tags.get("highway", "road")
            width = {
                "motorway": 10.5,
                "trunk": 9.5,
                "primary": 8.0,
                "secondary": 7.0,
                "tertiary": 6.0,
                "residential": 5.0,
                "service": 3.5,
                "footway": 1.5,
                "path": 1.2,
                "cycleway": 1.8,
            }.get(highway, 4.0)

            road = inkex.PathElement()
            road.path = inkex.Path(path_data)
            road.style = {
                "fill": "none",
                "stroke": "#777777",
                "stroke-width": str(width),
                "stroke-linecap": "round",
                "stroke-linejoin": "round",
            }
            road.set("data-osm-way-id", str(element.get("id", "")))
            road.set("data-osm-highway", highway)
            road.set("data-osm-name", tags.get("name", ""))
            road.set("data-roadcraft-source", "OpenStreetMap")
            layer.add(road)
            count += 1

        if count == 0:
            raise inkex.AbortExtension(
                "No highway ways were returned for this bounding box. "
                "Try a larger or different area."
            )

        self.svg.add(layer)
        self.msg(
            f"Imported {count} OSM road ways. "
            f"Approximate drawing extent: {width_mm:.1f} × {height_mm:.1f} mm "
            "(nominal 1:1000)."
        )


if __name__ == "__main__":
    ImportOSMRoads().run()
