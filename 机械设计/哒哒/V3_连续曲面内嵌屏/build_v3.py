from pathlib import Path
import sys,json,itertools
import cadquery as cq
HERE=Path(__file__).parent;ROOT=HERE.parents[2];sys.path.insert(0,str(ROOT/'机械设计'))
from render_geometry import render,BLACK,ORANGE
SRC=HERE.parent/'M03_宽体重建'
a=json.loads((SRC/'检查记录.json').read_text(encoding='utf-8'));parts={n:cq.importers.importStep(str(SRC/(n+'.step'))).val() for n in a if n!='summary'}
zt=a['summary']['reference_top'];zb=a['summary']['bottom_z'];zc=(zt+zb)/2;hz=(zt-zb)/2

def box(w,d,h,x=0,y=0,z=0):return cq.Workplane('XY').box(w,d,h,centered=(True,True,False)).translate((x,y,z)).val()
def ell(ax,by,cz):return cq.Solid.makeSphere(1,angleDegrees1=-90,angleDegrees2=90).transformGeometry(cq.Matrix([[ax,0,0,0],[0,by,0,0],[0,0,cz,0],[0,0,0,1]])).translate((0,0,zc))
def bounds(s):
 b=s.BoundingBox();return [b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax]
# True ellipsoidal whole side, no extruded vertical skirt. 152x116 accommodates curved inward shoulders.
outer=ell(76,58,hz);inner=ell(73.6,55.6,hz-2.4)
cover=outer.cut(inner)
# Local front truncation creates planar recessed screen interface, no external surround.
cover=cover.cut(box(220,100,120,0,-96,0))
cover=cover.cut(box(56,30,15,0,-46,59.5))
legs=[n for n in parts if n.startswith(('05_','07_'))]
for n in legs:
 b=parts[n].BoundingBox();cover=cover.cut(box(b.xlen+6,b.ylen+6,b.zlen+6,(b.xmin+b.xmax)/2,(b.ymin+b.ymax)/2,b.zmin-3))
# Bottom service plane retained inside curved silhouette; cutting avoids original large flat bottom plate protrusion.
variant={n:s for n,s in parts.items() if not n.startswith(('01_','03_','04_','09_','10_'))}
variant['01_internal_bottom_service']=parts['01_bottom_M3_clearance_proposal'].intersect(inner)
variant['03_V3_continuous_shell']=cover.cut(box(220,200,40,0,0,81))
variant['04_V3_curved_service_lid']=cover.intersect(box(220,200,40,0,0,81))
variant['08_OLED17009_exact']=parts['08_OLED17009_exact'].translate((0,0,-5))
variant['09_internal_PCB_edge_carrier']=box(73,3,2,0,-39,50).fuse(box(2,5,30,-35,-39,51)).fuse(box(2,5,30,35,-39,51))
for n in list(variant):
 if n.startswith(('11_','12_','13_','17_')):variant[n]=variant[n].translate((0,0,-5))
manifest=[];report={'date':'2026-11-29','units':'mm','reference_top':zt,'nominal_outer':[152,116,zt-zb],'screen_window_provisional':[56,15],'parts':{},'skin_pairs':[]}
assy=cq.Assembly(name='V3_CONTINUOUS_DRAFT');items=[]
for n,s in variant.items():
 c=ORANGE if n.startswith(('03_','04_','05_')) else BLACK
 if n.startswith('08_'):c=(.04,.12,.19)
 fp=HERE/(n+'.step');cq.exporters.export(s,str(fp));t=cq.importers.importStep(str(fp)).val()
 report['parts'][n]={'valid':t.isValid(),'solids':len(t.Solids()),'bounds':bounds(t)};manifest.append({'name':n,'path':str(fp),'color':c});assy.add(s,name=n,color=cq.Color(*c));items.append((n,s,c))
assy.export(str(HERE/'V3_连续曲面内嵌屏_装配草案.step'))
for n,s,c in items:
 if n.startswith(('03_','04_')):continue
 # Exact skin checks include all reference legs and all hardware, unlike M03 exclusions.
 for m,t,d in items:
  if not m.startswith(('03_','04_')):continue
  v=abs(s.intersect(t).Volume());dist=s.distance(t)
  report['skin_pairs'].append({'part':n,'skin':m,'intersection_mm3':v,'distance_mm':dist})
report['top_difference']=max(s.BoundingBox().zmax for n,s,c in items)-zt
(HERE/'检查记录.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
(HERE/'犀牛分层导入清单.json').write_text(json.dumps([{'id':'V3','name':'连续曲面内嵌屏','status':'DRAFT NOT PRINTABLE','groups':manifest}],ensure_ascii=False,indent=2),encoding='utf-8')
for view in ['iso','front','side','top']:
 render([(s,c,1) for n,s,c in items if n.startswith(('01_','02_','03_','04_','05_','07_','08_'))],HERE/(view+'.png'),view,focus=(0,0,48),scale=115)
render([(s,c,.12 if n.startswith(('03_','04_')) else 1) for n,s,c in items],HERE/'内部布局.png',focus=(0,0,48),scale=115)
print('DONE',len(items),flush=True)
