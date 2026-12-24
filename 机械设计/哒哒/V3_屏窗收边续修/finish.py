from pathlib import Path
import sys,json
import cadquery as cq
H=Path(__file__).parent;S=H.parent/'V3_屏窗二次返修';sys.path.insert(0,str(H.parents[1]));from render_geometry import render,ORANGE,BLACK
p={f.stem:cq.importers.importStep(str(f)).val() for f in S.glob('*.step') if f.name[:2].isdigit()}
def box(w,d,h,x,y,z):return cq.Workplane('XY').box(w,d,h,centered=(True,True,False)).translate((x,y,z)).val()
s=cq.importers.importStep(str(H/'03_V3_continuous_shell.step')).val()
right=s.intersect(box(150,200,130,75,0,0));s=right.fuse(right.mirror('YZ')).clean()
for x in [-36.5,36.5]:
 for z in [48,74]:
  s=s.cut(cq.Solid.makeCylinder(1.4,17.5,cq.Vector(x,-39.5,z),cq.Vector(0,1,0)))
  # Nut seat rear accessible, hex across flats 5.1mm, depth 2.4.
  nut=cq.Workplane('XZ').center(x,z).polygon(6,5.89).extrude(2.4).val().translate((0,-30,0))
  s=s.cut(nut)
p['03_V3_continuous_shell']=s
items=[];assy=cq.Assembly(name='SCREEN_BLEND_R3');r={'shell_valid':s.isValid(),'shell_solids':len(s.Solids()),'pairs':[],'fasteners':'4 x M2.5x18 proposed; hex nut AF5, thickness2; through hole2.8; nut recessAF5.1 depth2.4'}
oled=p['08_OLED17009_exact'];local=s.intersect(box(90,30,42,0,-33,42))
for n,v in [('wall',local)]+[(n,v) for n,v in p.items() if n.startswith('09_')]:r['pairs'].append({'part':n,'oled_overlap_mm3':abs(v.intersect(oled).Volume())})
for n,v in p.items():
 cq.exporters.export(v,str(H/(n+'.step')));c=ORANGE if n.startswith(('03','04','05')) else BLACK;assy.add(v,name=n,color=cq.Color(*c));items.append((n,v,c))
assy.export(str(H/'收边续修装配.step'))
(H/'局部检查.json').write_text(json.dumps(r,indent=2),encoding='utf-8')
for view in ['front','iso','side','top']:render([(v,c,1) for n,v,c in items if n.startswith(('03','04','08','09'))],H/(view+'.png'),view,focus=(0,-32,63),scale=50)
for name,clip,view in [('侧剖',box(1,100,70,0,-25,30),'side'),('顶剖',box(100,100,1,0,-25,67.098),'top')]:
 scene=[]
 for n,v,c in items:
  if n.startswith(('03','08','09')):
   q=v.intersect(clip)
   if q.Solids():scene.append((q,c,1))
 render(scene,H/(name+'.png'),view,focus=(0,-30,65),scale=40)
print(r,flush=True)

