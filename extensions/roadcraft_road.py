#!/usr/bin/env python3
"""Roadcraft path-based road builder for Inkscape."""
from __future__ import annotations
import inkex
from roadcraft_geometry import build_road_geometry, flatten_svg_path

class RoadcraftTools(inkex.EffectExtension):
 def add_arguments(self,pars):
  pars.add_argument("--tab",default="builder")
  pars.add_argument("--lanes_each_direction",type=int,default=1)
  pars.add_argument("--lane_width_m",type=float,default=3.25)
  pars.add_argument("--median_width_m",type=float,default=1.5)
  pars.add_argument("--sidewalk_width_m",type=float,default=2.0)
  pars.add_argument("--cycleway_width_m",type=float,default=0.0)
  pars.add_argument("--parking_width_m",type=float,default=0.0)
  pars.add_argument("--direction",default="two-way")
  pars.add_argument("--show_lane_markings",type=inkex.Boolean,default=True)
 def effect(self):
  selected=list(self.svg.selection.values())
  if len(selected)!=1: raise inkex.AbortExtension("도로 중심선으로 사용할 열린 경로(Path) 하나를 선택하세요.")
  source=selected[0]
  if source.tag_name!="path": raise inkex.AbortExtension("선택한 객체가 경로가 아닙니다. 베지어 곡선 도구(B)로 중심선을 그려 선택하세요.")
  transform=source.get("transform")
  if transform and transform.strip() not in ("","matrix(1,0,0,1,0,0)"):
   raise inkex.AbortExtension("변환된 경로는 현재 처리할 수 없습니다. 경로를 원래 좌표로 변환한 뒤 다시 실행하세요.")
  try:
   points=flatten_svg_path(source.get("d",""))
   result=build_road_geometry(points,self.options.lanes_each_direction,self.options.lane_width_m,self.options.median_width_m,self.options.sidewalk_width_m,self.options.cycleway_width_m,self.options.parking_width_m,self.options.direction,self.options.show_lane_markings)
  except ValueError as exc: raise inkex.AbortExtension(str(exc)) from exc
  group=inkex.Group()
  group.label=f"Roadcraft · {result['lane_count']} lanes · {result['width_m']:.1f} m"
  group.set("data-roadcraft-generated","road")
  group.set("data-roadcraft-length-m",f"{result['length_m']:.3f}")
  group.set("data-roadcraft-width-m",f"{result['width_m']:.3f}")
  group.set("data-roadcraft-lanes",str(result["lane_count"]))
  for shape in result["shapes"]:
   el=inkex.PathElement(); el.path=inkex.Path(shape["d"])
   style={"fill":shape["fill"],"stroke":shape["stroke"],"stroke-width":str(shape["stroke_width"]),"stroke-linecap":"round","stroke-linejoin":"round"}
   if shape["dash"]: style["stroke-dasharray"]=shape["dash"]
   el.style=style; el.label=shape["label"]; el.set("data-roadcraft-role",shape["role"]); group.add(el)
  self.svg.get_current_layer().add(group)
  source.label="Roadcraft · source centerline"; source.set("data-roadcraft-source","centerline"); source.style={"display":"none"}
  self.msg(f"도로 생성 완료 · 길이 {result['length_m']:.1f}m · 폭 {result['width_m']:.1f}m · 차로 {result['lane_count']}개")

if __name__=="__main__": RoadcraftTools().run()
