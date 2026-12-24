from pathlib import Path
import cadquery as cq,json
h=Path('机械设计/哒哒/V3_屏窗二次返修');s=cq.importers.importStep(str(h/'03_V3_continuous_shell.step')).val()
es=[e for e in s.Edges() if abs(e.BoundingBox().ymin+42)<.01 and abs(e.BoundingBox().ymax+42)<.01 and e.geomType()!='LINE' and e.Length()>20]
try:
 t=s.fillet(.8,es);cq.exporters.export(t,str(h/'曲面收边候选.step'));print('SUCCESS',len(es),t.isValid())
except Exception as e:print('FAILED',str(e)[:150])
