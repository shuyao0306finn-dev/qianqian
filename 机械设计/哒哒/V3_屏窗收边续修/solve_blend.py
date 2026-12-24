from pathlib import Path
import cadquery as cq,json
H=Path(__file__).parent;S=H.parent/'V3_屏窗二次返修'
s=cq.importers.importStep(str(S/'03_V3_continuous_shell.step')).val();log=[]
es=[e for e in s.Edges() if abs(e.BoundingBox().ymin+42)<.01 and abs(e.BoundingBox().ymax+42)<.01 and e.geomType()!='LINE' and e.Length()>20]
for i,e in enumerate(es):
 for rad in [.3,.6,1.0]:
  try:
   t=s.fillet(rad,[e]);ok=t.isValid();log.append({'edge':i,'length':e.Length(),'radius':rad,'valid':ok})
   if ok:
    cq.exporters.export(t,str(H/'有效收边候选.step'));(H/'候选记录.json').write_text(json.dumps(log,indent=2),encoding='utf-8');print('VALID',i,rad,flush=True);raise SystemExit
  except SystemExit:raise
  except Exception as x:log.append({'edge':i,'radius':rad,'error':str(x)[:80]})
(H/'候选记录.json').write_text(json.dumps(log,indent=2),encoding='utf-8');print('NO VALID',flush=True)
