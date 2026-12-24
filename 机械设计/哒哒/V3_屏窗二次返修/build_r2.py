from pathlib import Path
import sys,json
import cadquery as cq
H=Path(__file__).parent;S=H.parent/'V3_屏窗局部返修';sys.path.insert(0,str(H.parents[1]));from render_geometry import render,ORANGE,BLACK
p={f.stem:cq.importers.importStep(str(f)).val() for f in S.glob('*.step') if f.name[:2].isdigit()}
def box(w,d,h,x,y,z):return cq.Workplane('XY').box(w,d,h,centered=(True,True,False)).translate((x,y,z)).val()
oled=p['08_OLED17009_exact'].translate((0,2,0));p['08_OLED17009_exact']=oled
# Keep >2mm mask wall while moving entire module behind it; full rectangular module cavity.
cavity=box(66.5,16,32,0,-31.9,45.4)
shell=p['03_V3_continuous_shell'].cut(cavity)
fillet={'success':False}
try:
 es=[e for e in shell.Edges() if abs(e.BoundingBox().ymin+42)<.01 and abs(e.BoundingBox().ymax+42)<.01 and e.Length()>100]
 shell=shell.fillet(2,es);fillet={'success':True,'radius_mm':2,'edges':len(es)}
except Exception as e:fillet['error']=str(e)[:200]
# Pair of rear pressure bars and shell-mounted M2.5 through-bosses; board edge only, never glass.
fixed=[];bars=[]
for x in [-36.5,36.5]:
 for z in [48,74]:
  boss=box(6,8,6,x,-34,z-3)
  drill=cq.Solid.makeCylinder(1.4,12,cq.Vector(x,-40,z),cq.Vector(0,1,0))
  fixed.append(boss.cut(drill))
 bar=box(4,2.5,32,x,-29,45)
 for z in [48,74]:bar=bar.cut(cq.Solid.makeCylinder(1.4,8,cq.Vector(x,-33,z),cq.Vector(0,1,0)))
 # Narrow rear PCB support pads clear electronics in central region, dimensions pending actual edge keepout.
 pad=box(.7,3.9,22,32.1 if x>0 else -32.1,-33.45,50)
 bridge=box(7,2.5,22,35.2 if x>0 else -35.2,-32,50)
 bars.append(bar.fuse(pad).fuse(bridge))
# Attach bosses with transverse ribs to local front wall outside module cavity.
for x in [-36.5,36.5]:
 shell=shell.fuse(box(6,4,32,x,-38.5,45))
for v in fixed:shell=shell.fuse(v)
p['03_V3_continuous_shell']=shell
p.pop('09_internal_PCB_edge_carrier',None)
for i,s in enumerate(bars):p['09_rear_retainer_'+str(i)]=s
report={'units':'mm','front_wall_remaining_nominal_mm':2.1,'glass_recess_mm':2.6,'cavity_size':[66.5,16,32],'fillet':fillet,'pairs':[],'parts':{}}
# Local exact Boolean checks, small front-wall subset prevents whole-shell long distance calculation.
local=shell.intersect(box(90,30,42,0,-33,42))
for n,a,b in [('front_wall_vs_full_OLED',local,oled)]+[(n,s,oled) for n,s in p.items() if n.startswith('09_')]:
 report['pairs'].append({'name':n,'intersection_mm3':abs(a.intersect(b).Volume())})
assy=cq.Assembly(name='SCREEN_R2_DRAFT');items=[]
for n,s in p.items():
 fp=H/(n+'.step');cq.exporters.export(s,str(fp));r=cq.importers.importStep(str(fp)).val();report['parts'][n]={'valid':r.isValid(),'solids':len(r.Solids())};c=ORANGE if n.startswith(('03','04','05')) else BLACK;assy.add(s,name=n,color=cq.Color(*c));items.append((n,s,c))
assy.export(str(H/'屏窗二次返修装配.step'))
(H/'局部检查.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
for view in ['front','iso','side','top']:render([(s,c,1) for n,s,c in items if n.startswith(('03','04','08','09'))],H/(view+'.png'),view,focus=(0,-32,63),scale=50)
for name,clip,view in [('侧剖',box(1,100,70,0,-25,30),'side'),('顶剖',box(100,100,1,0,-25,67.098),'top')]:
 scene=[]
 for n,s,c in items:
  if n.startswith(('03','08','09')):
   q=s.intersect(clip)
   if q.Solids():scene.append((q,c,1))
 render(scene,H/(name+'.png'),view,focus=(0,-30,65),scale=40)
print(json.dumps({'fillet':fillet,'pairs':report['pairs']}),flush=True)

