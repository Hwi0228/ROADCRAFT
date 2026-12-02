import unittest

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "extensions"))

from roadcraft_core import format_level_name


class RoadcraftCoreTests(unittest.TestCase):
    def test_level_names(self):
        self.assertEqual(format_level_name(8), "Z +8.0 m")
        self.assertEqual(format_level_name(-6), "Z -6.0 m")
        self.assertEqual(format_level_name(0), "Z 0.0 m")


if __name__ == "__main__":
    unittest.main()
