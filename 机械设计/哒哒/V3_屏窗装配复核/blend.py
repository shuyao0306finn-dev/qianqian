from pathlib import Path
import cadquery as cq
h=Path(__file__).parent
zc=61.4090555173; hz=30.5787954173
sphere=cq.Solid.makeSphere(1,angleDegrees1=-90,angleDegrees2=90)
outer=sphere.transformGeometry(cq.Matrix([[76,0,0,0],[0,58,0,0],[0,0,hz,0],[0,0,0,1]])).translate((0,0,zc))
cut=cq.Workplane('XY').box(220,100,120).translate((0,-92,60)).val()
flat=outer.cut(cut)
es=[e for e in flat.Edges() if abs(e.BoundingBox().ymin+42)<.01 and abs(e.BoundingBox().ymax+42)<.01]
print([(e.Length(),e.geomType()) for e in es],flush=True)
for r in [8,6,4,2]:
 try:
  rounded=flat.fillet(r,es)
  print(r,rounded.isValid(),rounded.Volume(),flush=True)
  if rounded.isValid():
   cq.exporters.export(rounded,str(h/'圆滑前壳构造体.step'));break
 except Exception as exc:print(r,str(exc)[:120],flush=True)

