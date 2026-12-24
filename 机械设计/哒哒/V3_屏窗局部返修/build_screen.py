from pathlib import Path
import sys,json
import cadquery as cq
H=Path(__file__).parent;S=H.parent/'V3_连续曲面内嵌屏';sys.path.insert(0,str(H.parents[1]));from render_geometry import render,BLACK,ORANGE
p={f.stem:cq.importers.importStep(str(f)).val() for f in S.glob('*.step') if f.name[:2].isdigit()}
def box(w,d,h,x=0,y=0,z=0):return cq.Workplane('XY').box(w,d,h,centered=(True,True,False)).translate((x,y,z)).val()
zc=61.4090555173;hz=30.5787954173
def ell(a,b,c):return cq.Solid.makeSphere(1,angleDegrees1=-90,angleDegrees2=90).transformGeometry(cq.Matrix([[a,0,0,0],[0,b,0,0],[0,0,c,0],[0,0,0,1]])).translate((0,0,zc))
o=ell(76,58,hz);inn=ell(73.6,55.6,hz-2.4)
# Integrated planar closure, no independent ellipse component; screen moves into interior.
cover=o.cut(inn).cut(box(220,100,120,0,-92,0))
closure=o.intersect(box(220,2.4,120,0,-40.8,0))
cover=cover.fuse(closure)
cz=72.69826709-5.6
cover=cover.cut(box(57.4,16,16, -.02241846,-42,cz-8))
for n,s in p.items():
 if n.startswith(('05_','07_')):
  b=s.BoundingBox();cover=cover.cut(box(b.xlen+6,b.ylen+6,b.zlen+6,(b.xmin+b.xmax)/2,(b.ymin+b.ymax)/2,b.zmin-3))
p['03_V3_continuous_shell']=cover.cut(box(220,200,40,0,0,81));p['04_V3_curved_service_lid']=cover.intersect(box(220,200,40,0,0,81))
p['08_OLED17009_exact']=p['08_OLED17009_exact'].translate((0,4,-5.6))
p['09_internal_PCB_edge_carrier']=box(70,2,2,0,-35,45).fuse(box(2,4,29,-34,-35,46)).fuse(box(2,4,29,34,-35,46))
r={'units':'mm','glass_reference_center_xz':[-.02241846,cz],'window_center_xz':[-.02241846,cz],'window_size':[57.4,16],'glass_front_y':-41.40000066,'front_plane_y':-42,'active_area':'Unconfirmed placement; no pixel clipping pass','parts':{}}
assy=cq.Assembly(name='V3_SCREEN_LOCAL_REPAIR');it=[]
for n,s in p.items():
 fp=H/(n+'.step');cq.exporters.export(s,str(fp));t=cq.importers.importStep(str(fp)).val();r['parts'][n]={'valid':t.isValid(),'solids':len(t.Solids())};c=ORANGE if n.startswith(('03','04','05')) else BLACK;it.append((n,s,c));assy.add(s,name=n,color=cq.Color(*c))
assy.export(str(H/'V3_屏窗返修装配.step'))
local=[(s,c,1) for n,s,c in it if n.startswith(('03','04','08','09'))]
for v in ['front','iso','side','top']:render(local,H/('局部_'+v+'.png'),v,focus=(0,-35,63),scale=49)
render([(s,c,1) for n,s,c in it if n.startswith(('01','02','03','04','05','07','08'))],H/'整机核对.png',focus=(0,0,48),scale=115)
# Section solids, not an illustration pretending to be a cut.
for label,clip in [('侧剖',box(2,160,100,0,-10,25)),('顶剖',box(180,160,1,0,-10,cz))]:
 scene=[]
 for n,s,c in it:
  if n.startswith(('03','04','08','09')):
   q=s.intersect(clip)
   if q.Solids():scene.append((q,c,1))
 render(scene,H/(label+'.png'),'side' if label=='侧剖' else 'top',focus=(0,-35,cz),scale=40)
(H/'检查记录.json').write_text(json.dumps(r,indent=2),encoding='utf-8');print('DONE',len(p),flush=True)
