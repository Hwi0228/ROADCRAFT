import sys, unittest, xml.etree.ElementTree as ET
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"extensions"))
from roadcraft_geometry import flatten_svg_path, offset_polyline, polyline_length, build_road_geometry

class RoadGeometryTests(unittest.TestCase):
 def test_line_relative(self):
  p=flatten_svg_path("M0 0 l100 0 l0 100"); self.assertEqual(p,[(0.,0.),(100.,0.),(100.,100.)]); self.assertEqual(polyline_length(p),200)
 def test_cubic(self):
  p=flatten_svg_path("M0 0 C0 100 100 100 100 0"); self.assertGreater(len(p),10); self.assertGreater(polyline_length(p),100)
 def test_quadratic_smooth(self):
  p=flatten_svg_path("M0 0 Q50 100 100 0 T200 0"); self.assertEqual(p[-1],(200.,0.)); self.assertGreater(len(p),15)
 def test_offset(self):
  self.assertEqual(offset_polyline([(0,0),(100,0)],5),[(0.,5.),(100.,5.)])
 def test_components(self):
  r=build_road_geometry([(0,0),(1000,0)],lanes_each_direction=2,cycleway_width_m=2,parking_width_m=2)
  roles={s["role"] for s in r["shapes"]}; self.assertIn("carriageway",roles); self.assertIn("sidewalk",roles); self.assertIn("lane-marking",roles); self.assertIn("cycleway",roles); self.assertIn("parking",roles); self.assertEqual(r["lane_count"],4)
 def test_oneway(self):
  r=build_road_geometry([(0,0),(1000,0)],direction="one-way",lanes_each_direction=2,median_width_m=3)
  roles={s["role"] for s in r["shapes"]}; self.assertNotIn("median",roles); self.assertNotIn("center-line",roles); self.assertEqual(r["lane_count"],2)
 def test_closed_path_rejected(self):
  with self.assertRaises(ValueError): flatten_svg_path("M0 0 L10 0 L10 10 Z")
 def test_multiple_subpaths_rejected(self):
  with self.assertRaises(ValueError): flatten_svg_path("M0 0 L10 0 M20 0 L30 0")
 def test_extension_xml_is_well_formed(self):
  root=Path(__file__).resolve().parents[1]
  ET.parse(root/"extensions"/"roadcraft_road.inx")
  ET.parse(root/"symbols"/"roadcraft-symbols.svg")
 def test_bad_width(self):
  with self.assertRaises(ValueError): build_road_geometry([(0,0),(10,0)],lane_width_m=0)
if __name__=="__main__": unittest.main()