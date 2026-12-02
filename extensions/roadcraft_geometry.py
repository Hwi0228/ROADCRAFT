"""Path-based road geometry engine (SVG user units, road dimensions in metres)."""
from __future__ import annotations
import math, re
SVG_UNITS_PER_METRE = 96.0 / 0.0254

def _dist(a,b): return math.hypot(b[0]-a[0], b[1]-a[1])
def _cubic(p0,p1,p2,p3,t):
 u=1-t
 return (u**3*p0[0]+3*u*u*t*p1[0]+3*u*t*t*p2[0]+t**3*p3[0],u**3*p0[1]+3*u*u*t*p1[1]+3*u*t*t*p2[1]+t**3*p3[1])
def _quad(p0,p1,p2,t):
 u=1-t
 return (u*u*p0[0]+2*u*t*p1[0]+t*t*p2[0],u*u*p0[1]+2*u*t*p1[1]+t*t*p2[1])

def flatten_svg_path(data,curve_steps=16):
 tokens=re.findall(r"[A-Za-z]|[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?",data or "")
 if not tokens: raise ValueError("선택한 객체에서 유효한 SVG 경로를 찾지 못했습니다.")
 supported=set("MmLlHhVvCcSsQqTtZz")
 pts=[]; cur=(0.,0.); start=None; cprev=qprev=None; cmd=None; i=0
 def num():
  nonlocal i
  if i>=len(tokens) or tokens[i].isalpha(): raise ValueError("SVG 경로 데이터가 올바르지 않습니다.")
  v=float(tokens[i]); i+=1; return v
 def point(rel):
  x,y=num(),num()
  return (cur[0]+x,cur[1]+y) if rel else (x,y)
 while i<len(tokens):
  if tokens[i].isalpha():
   cmd=tokens[i]; i+=1
   if cmd not in supported: raise ValueError(f"지원하지 않는 SVG 경로 명령: {cmd}")
  if cmd is None: raise ValueError("SVG 경로가 명령으로 시작하지 않습니다.")
  op=cmd.upper(); rel=cmd.islower()
  if op=="Z":
   if start is not None and _dist(cur,start)>1e-8: pts.append(start)
   cur=start or cur; cprev=qprev=None; cmd=None; continue
  if op=="M":
   if start is not None: raise ValueError("여러 개의 하위 경로가 포함되어 있습니다. 중심선 하나만 선택해 주세요.")
   cur=point(rel); start=cur; pts.append(cur); cmd="l" if rel else "L"
  elif op=="L": cur=point(rel); pts.append(cur); cprev=qprev=None
  elif op=="H":
   x=num(); cur=(cur[0]+x if rel else x,cur[1]); pts.append(cur); cprev=qprev=None
  elif op=="V":
   y=num(); cur=(cur[0],cur[1]+y if rel else y); pts.append(cur); cprev=qprev=None
  elif op in ("C","S"):
   p0=cur
   if op=="C": p1=point(rel)
   else: p1=(2*cur[0]-cprev[0],2*cur[1]-cprev[1]) if cprev else cur
   p2,p3=point(rel),point(rel)
   pts.extend(_cubic(p0,p1,p2,p3,j/curve_steps) for j in range(1,curve_steps+1))
   cur,cprev,qprev=p3,p2,None
  elif op in ("Q","T"):
   p0=cur
   if op=="Q": p1=point(rel)
   else: p1=(2*cur[0]-qprev[0],2*cur[1]-qprev[1]) if qprev else cur
   p2=point(rel)
   pts.extend(_quad(p0,p1,p2,j/curve_steps) for j in range(1,curve_steps+1))
   cur,qprev,cprev=p2,p1,None
 cleaned=[]
 for p in pts:
  if not cleaned or _dist(cleaned[-1],p)>1e-7: cleaned.append(p)
 if len(cleaned)>2 and _dist(cleaned[0],cleaned[-1])<1e-7: cleaned.pop()
 if len(cleaned)<2: raise ValueError("열린 도로 중심선은 두 점 이상이어야 합니다.")
 if start is not None and pts and _dist(pts[-1],start)<1e-7: raise ValueError("닫힌 경로가 아니라 열린 중심선을 선택해 주세요.")
 return cleaned

def polyline_length(points): return sum(_dist(a,b) for a,b in zip(points,points[1:]))
def offset_polyline(points,distance):
 normals=[]
 for a,b in zip(points,points[1:]):
  length=_dist(a,b)
  if length<1e-9: raise ValueError("중심선에 중복된 점이 있습니다.")
  dx,dy=(b[0]-a[0])/length,(b[1]-a[1])/length
  normals.append((-dy,dx))
 result=[]
 for i,p in enumerate(points):
  if i==0: n,f=normals[0],1.
  elif i==len(points)-1: n,f=normals[-1],1.
  else:
   n1,n2=normals[i-1],normals[i]; sx,sy=n1[0]+n2[0],n1[1]+n2[1]; sl=math.hypot(sx,sy)
   if sl<1e-8: n,f=n2,1.
   else:
    n=(sx/sl,sy/sl); dot=n[0]*n2[0]+n[1]*n2[1]; f=min(4.,1/max(abs(dot),.25))
  result.append((p[0]+n[0]*distance*f,p[1]+n[1]*distance*f))
 return result
def _path(points,close=False):
 if not points:return ""
 return "M "+" L ".join(f"{x:.3f},{y:.3f}" for x,y in points)+(" Z" if close else "")
def band_path(points,a,b): return _path(offset_polyline(points,a)+list(reversed(offset_polyline(points,b))),True)
def offset_path(points,d): return _path(offset_polyline(points,d))

def build_road_geometry(points,lanes_each_direction=1,lane_width_m=3.25,median_width_m=1.5,sidewalk_width_m=2.,cycleway_width_m=0.,parking_width_m=0.,direction="two-way",show_lane_markings=True):
 if not 1<=int(lanes_each_direction)<=6: raise ValueError("방향별 차로 수는 1~6개여야 합니다.")
 for name,v,mx in (("차로 폭",lane_width_m,6),("중앙분리대 폭",median_width_m,20),("보도 폭",sidewalk_width_m,20),("자전거도로 폭",cycleway_width_m,10),("주차 차로 폭",parking_width_m,5)):
  if v<0 or v>mx: raise ValueError(f"{name}은 0~{mx}m 범위여야 합니다.")
 if lane_width_m<=0: raise ValueError("차로 폭은 0보다 커야 합니다.")
 if direction not in ("two-way","one-way"): raise ValueError("도로 방향 설정이 올바르지 않습니다.")
 lanes=int(lanes_each_direction)*(2 if direction=="two-way" else 1)
 carriage=lanes*lane_width_m; median=median_width_m if direction=="two-way" else 0.; half=(carriage+median)/2
 px=SVG_UNITS_PER_METRE; shapes=[]
 def add(role,d,fill,stroke="none",sw=0,dash=None,label=None):
  shapes.append({"role":role,"d":d,"fill":fill,"stroke":stroke,"stroke_width":sw*px,"dash":dash,"label":label or role})
 for side,sign in (("left",1),("right",-1)):
  cur=half
  if parking_width_m: add("parking",band_path(points,sign*(cur+parking_width_m),sign*cur),"#777b7d",label=side+" parking"); cur+=parking_width_m
  if cycleway_width_m: add("cycleway",band_path(points,sign*(cur+cycleway_width_m),sign*cur),"#5d9b91",label=side+" cycleway"); cur+=cycleway_width_m
  if sidewalk_width_m: add("sidewalk",band_path(points,sign*(cur+sidewalk_width_m),sign*cur),"#c8c4b9",label=side+" sidewalk"); cur+=sidewalk_width_m
 add("carriageway",band_path(points,half,-half),"#4b5055","#30363b",.12,label="Carriageway")
 if median>0: add("median",band_path(points,median/2,-median/2),"#a8aa91","#777b70",.08,label="Median")
 if show_lane_markings:
  if median>0:
   for side,sign in (("left",1),("right",-1)):
    for lane in range(1,int(lanes_each_direction)): add("lane-marking",offset_path(points,sign*(median/2+lane*lane_width_m)),"none","#f5edcf",.12,"2,1.7",side+" lane divider")
  elif direction=="two-way":
   for delta in (-.07,.07): add("center-line",offset_path(points,delta),"none","#f3d76a",.16,label="Double center line")
   for sign in (-1,1):
    for lane in range(1,int(lanes_each_direction)): add("lane-marking",offset_path(points,sign*lane*lane_width_m),"none","#f5edcf",.12,"2,1.7","Lane divider")
  else:
   for lane in range(1,lanes): add("lane-marking",offset_path(points,-half+lane*lane_width_m),"none","#f5edcf",.12,"2,1.7","Lane divider")
 for edge in (-half,half): add("curb-line",offset_path(points,edge),"none","#e1ddd1",.18,label="Carriageway edge")
 length=polyline_length(points)/px
 width=2*(half+parking_width_m+cycleway_width_m+sidewalk_width_m)
 return {"shapes":shapes,"length_m":length,"width_m":width,"lane_count":lanes}
