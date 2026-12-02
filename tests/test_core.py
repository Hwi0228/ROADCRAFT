import unittest
from pathlib import Path
import sys
import types

# Catalog metadata can be tested without launching Inkscape.
sys.modules.setdefault("inkex", types.ModuleType("inkex"))

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "extensions"))

from roadcraft_core import format_level_name
from roadcraft_library import ROAD_PRESETS, INTERSECTIONS, ROUNDABOUTS


class RoadcraftLibraryTests(unittest.TestCase):
    def test_road_catalog_has_39_presets(self):
        self.assertEqual(len(ROAD_PRESETS), 39)

    def test_intersection_and_roundabout_catalogs(self):
        self.assertEqual(len(INTERSECTIONS), 8)
        self.assertEqual(len(ROUNDABOUTS), 7)

    def test_preset_dimensions_are_positive(self):
        for _, lanes, width, _, _ in ROAD_PRESETS.values():
            self.assertGreaterEqual(lanes, 1)
            self.assertGreater(width, 0)

    def test_level_names(self):
        self.assertEqual(format_level_name(8), "Z +8.0 m")
        self.assertEqual(format_level_name(-6), "Z -6.0 m")
        self.assertEqual(format_level_name(0), "Z 0.0 m")


if __name__ == "__main__":
    unittest.main()
