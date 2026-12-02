import unittest

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "extensions"))

from roadcraft_core import bbox_dimensions_mm, format_level_name, parse_bbox, project_lonlat


class RoadcraftCoreTests(unittest.TestCase):
    def test_parse_bbox(self):
        self.assertEqual(
            parse_bbox("127.0,37.5,127.01,37.51"),
            (127.0, 37.5, 127.01, 37.51),
        )

    def test_parse_bbox_rejects_wrong_order(self):
        with self.assertRaises(ValueError):
            parse_bbox("127.01,37.5,127.0,37.51")

    def test_parse_bbox_rejects_large_area(self):
        with self.assertRaises(ValueError):
            parse_bbox("120,30,121,31")

    def test_center_projects_to_origin(self):
        bbox = (127.0, 37.5, 127.01, 37.51)
        center = project_lonlat(127.005, 37.505, bbox)
        self.assertAlmostEqual(center[0], 0.0)
        self.assertAlmostEqual(center[1], 0.0)

    def test_bbox_dimensions_are_positive(self):
        width, height = bbox_dimensions_mm((127.0, 37.5, 127.01, 37.51))
        self.assertGreater(width, 0)
        self.assertGreater(height, 0)

    def test_level_names(self):
        self.assertEqual(format_level_name(8), "Z +8.0 m")
        self.assertEqual(format_level_name(-6), "Z -6.0 m")
        self.assertEqual(format_level_name(0), "Z 0.0 m")


if __name__ == "__main__":
    unittest.main()
