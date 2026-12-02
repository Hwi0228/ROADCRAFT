import sys, unittest, xml.etree.ElementTree as ET
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"extensions"))
from roadcraft_geometry import flatten_svg_path, offset_polyline, polyline_length, build_road_geometry
from roadcraft_network import snap_point, smooth_polyline, build_roundabout, build_cloverleaf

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
  ET.parse(root/"extensions"/"roadcraft_junction.inx")
  ET.parse(root/"symbols"/"roadcraft-symbols.svg")
 def test_bad_width(self):
  with self.assertRaises(ValueError): build_road_geometry([(0,0),(10,0)],lane_width_m=0)

class RoadNetworkTests(unittest.TestCase):
 def test_snap_to_segment(self):
  result=snap_point((5,2), [[(0,0),(10,0)]], 3)
  self.assertTrue(result["snapped"])
  self.assertEqual(result["point"], (5.0,0.0))
 def test_snap_outside_tolerance(self):
  self.assertFalse(snap_point((5,5), [[(0,0),(10,0)]], 2)["snapped"])
 def test_smooth_curve_preserves_endpoints(self):
  points=[(0,0),(10,10),(20,0)]
  curve=smooth_polyline(points, samples_per_segment=4)
  self.assertEqual(curve[0], points[0])
  self.assertEqual(curve[-1], points[-1])
  self.assertGreater(len(curve),len(points))
 def test_roundabout_shapes(self):
  result=build_roundabout(0,0)
  roles={s["role"] for s in result["shapes"]}
  self.assertIn("circulating-road",roles)
  self.assertIn("central-island",roles)
  self.assertEqual(sum(s["role"]=="approach-road" for s in result["shapes"]),4)
 def test_cloverleaf_shapes(self):
  result=build_cloverleaf(0,0)
  self.assertEqual(sum(s["role"]=="cloverleaf-ramp" for s in result["shapes"]),4)
 def test_invalid_roundabout(self):
  with self.assertRaises(ValueError): build_roundabout(0,0,outer_radius=30,island_radius=50)

if __name__=="__main__": unittest.main()