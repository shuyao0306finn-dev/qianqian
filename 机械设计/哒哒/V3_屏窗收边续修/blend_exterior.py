from pathlib import Path
import cadquery as cq,json
H=Path(__file__).parent;S=H.parent/'V3_屏窗二次返修';s=cq.importers.importStep(str(S/'03_V3_continuous_shell.step')).val()
es=[e for e in s.Edges() if abs(e.BoundingBox().ymin+42)<.01 and abs(e.BoundingBox().ymax+42)<.01 and e.geomType()!='LINE' and e.Length()>20]
log=[]
for e in list(reversed(es[:4])):
 center=e.Center();cands=sorted(s.Edges(),key=lambda v:(v.Center()-center).Length);done=False
 for rad in [1.0,.6,.3]:
  try:
   t=s.fillet(rad,[cands[0]])
   if t.isValid():s=t;log.append({'source_length':e.Length(),'radius':rad,'valid':True});done=True;break
  except Exception:pass
 if not done:log.append({'source_length':e.Length(),'valid':False})
cq.exporters.export(s,str(H/'03_V3_continuous_shell.step'));(H/'收边记录.json').write_text(json.dumps(log,indent=2),encoding='utf-8');print(log,flush=True)

