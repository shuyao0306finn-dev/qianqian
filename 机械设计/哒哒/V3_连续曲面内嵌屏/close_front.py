from pathlib import Path
import cadquery as cq
h=Path(__file__).parent
p=h/'03_V3_continuous_shell.step';s=cq.importers.importStep(str(p)).val()
# Close planar front with an internal mask; no external protruding frame.
plate=cq.Workplane('XZ').ellipse(38,23).extrude(2.4).val().translate((0,-43.6,61.4))
hole=cq.Workplane('XY').box(56,12,15).translate((0,-45,67)).val();plate=plate.cut(hole)
s=s.fuse(plate);cq.exporters.export(s,str(p))
assy=cq.Assembly(name='V3_DRAFT')
for f in h.glob('*.step'):
 if f.name[:2].isdigit():assy.add(cq.importers.importStep(str(f)).val(),name=f.stem)
assy.export(str(h/'V3_连续曲面内嵌屏_装配草案.step'))
