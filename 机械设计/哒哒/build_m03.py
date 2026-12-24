from pathlib import Path
import sys,json,hashlib,itertools
import cadquery as cq
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from render_geometry import load_robot,render,BLACK,ORANGE
OUT=Path(__file__).parent/'M03_宽体重建';OUT.mkdir(exist_ok=True)
def box(w,d,h,x=0,y=0,z=0):return cq.Workplane('XY').box(w,d,h,centered=(True,True,False)).translate((x,y,z)).val()
def rr(w,d,h,z,r=10):return cq.Workplane('XY').box(w,d,h,centered=(True,True,False)).edges('|Z').fillet(r).translate((0,0,z)).val()
def bd(s):
 b=s.BoundingBox();return {'min':[b.xmin,b.ymin,b.zmin],'max':[b.xmax,b.ymax,b.zmax],'size':[b.xlen,b.ylen,b.zlen]}
def cyl(r,h,x,y,z):return cq.Solid.makeCylinder(r,h,cq.Vector(x,y,z))
r=load_robot();z0=r[142][1].BoundingBox().zmin;zt=r[146][1].BoundingBox().zmax
parts=[]
def add(n,s,c=BLACK,kind='structure'):parts.append((n,s,c,kind))
levels=[(136,96,z0+3,23),(136,96,62,23),(126,90,80,24),(110,78,zt,25)]
def loft(inset=0):return cq.Solid.makeLoft([cq.Workplane(obj=rr(w-inset,d-inset,1,z,rad-inset/2)).faces('<Z').val().outerWire() for w,d,z,rad in levels],False)
shell=loft().cut(loft(4.8));cut=box(78,25,36,0,-44,53)
for x in [-59,59]:
 for y in [-19.35,18.75]:shell=shell.cut(box(30,36,35,x,y,35))
shell=shell.cut(cut);upper=box(200,200,30,0,0,85)
lid=shell.intersect(upper).fuse(rr(110,78,2,zt-2,25)).cut(cut);shell=shell.cut(upper)
bottom=rr(136,96,3,z0,23)
frame=rr(130,90,4,35,20).cut(rr(96,82,8,33,6))
# Four support seats for real measured ears, replaceable clamping strips; slot pitch remains uncommitted.
for x in [-57.4,57.4]:
 for y in [-19.35,18.75]:
  seat=box(20,38,5,x,y,50.30).cut(box(12.87,23.32,8,x,y,49))
  web=box(20,3,15.3,x,y-17,35).fuse(box(20,3,15.3,x,y+17,35))
  frame=frame.fuse(seat).fuse(web)
# Shared bottom/frame fasteners: M3 clearance proposal, captive nut detail pending.
for x in [-43,43]:
 for y in [-35,35]:
  frame=frame.fuse(cyl(4.5,35-z0-3,x,y,z0+3)).cut(cyl(1.7,45,x,y,z0-1))
  bottom=bottom.cut(cyl(1.7,5,x,y,z0-1))
for sx in [-57.4,57.4]:
 for sy in [-19.35,18.75]:frame=frame.cut(box(12.87,23.32,18,sx,sy,37.7))
frame=frame.cut(shell)
add('01_bottom_M3_clearance_proposal',bottom);add('02_frame_ear_support_measured',frame)
add('03_rounded_shell',shell,ORANGE);add('04_service_lid',lid,ORANGE)
# Preserve only printed Sesame femur/foot components, no old SG90 bodies in production layers.
for i in [8,9,12,13,26,27,30,31]:
 n,s,c=r[i];b=s.BoundingBox();sgn=1 if b.xmin+b.xmax>0 else -1
 add('05_leg_reference_'+str(i),s.translate((sgn*32,0,0)),ORANGE,'reference')
# Measured MG90S envelope: conservative body height through shaft top, NOT detailed casing or actual shaft placement.
for x in [-57.4,57.4]:
 for y in [-19.35,18.75]:
  s=box(12.27,22.72,31.75,x,y,38).fuse(box(12.27,32.39,2.63,x,y,55.30))
  add('06_MG90S_hip_envelope_'+str(x)+'_'+str(y),s,(.25,.27,.3),'hardware_proxy')
# Knee reference bodies remain explicitly isolated for reference rather than pretend known pose transform.
for i in [10,14,28,29]:
 n,s,c=r[i];b=s.BoundingBox();sgn=1 if b.xmin+b.xmax>0 else -1
 add('07_knee_SG90_REFERENCE_'+str(i),s.translate((sgn*32,0,0)),BLACK,'reference')
p=ROOT/'OLED选型资料/2_23inch_oled_hat_sku17009.stp';oled=cq.importers.importStep(str(p)).val();b=oled.BoundingBox()
oled=oled.translate((-(b.xmin+b.xmax)/2,-(b.ymin+b.ymax)/2,0)).rotate((0,0,0),(1,0,0),90).translate((0,-43,72))
add('08_OLED17009_exact',oled,(.08,.17,.24),'hardware')
add('09_screen_removable_carrier',box(73,3,3,0,-40,53).fuse(box(3,9,35,-36,-42,53)).fuse(box(3,9,35,36,-42,53)))
add('10_face_removable',box(82,2.4,38,0,-50,53).cut(box(78,8,35,0,-50,54.5)),ORANGE)
add('11_S3_conservative',box(63.1,28,18.6,0,22,69),(0.1,.45,.3),'hardware_proxy')
add('12_S2_headers_budget',box(34.4,26.4,12,35,-18,70),(0.1,.45,.3),'hardware_proxy')
add('13_speaker',box(35,25,6.2,-35,-18,72),BLACK,'hardware_proxy')
add('14_battery_UNSELECTED',box(58,28,18,0,-12,40),(.45,.3,.6),'budget')
add('15_power_reg_service_52x32x18',box(52,32,18,-18,22,42),(.25,.45,.65),'budget')
add('16_logic_reg_service_30x30x18',box(30,30,18,30,22,42),(.25,.45,.65),'budget')
# Removable electronics shelf, strap slots rather than invented PCB mounting holes.
shelf=rr(98,61,3,65,8)
for x in [-40,40]:
 for y in [-20,20]:shelf=shelf.cut(box(3,12,6,x,y,64))
add('17_electronics_shelf_strap_slots',shelf)
# Extract cylindrical-face evidence from original CAD; all cylinders, no arbitrary choice as definitive joint axis.
evidence=[]
for i in [0,2,4,6,8,9,10,12,13,14,26,27,28,29,30,31]:
 for f in r[i][1].Faces():
  if f.geomType()=='CYLINDER':
   from OCP.BRepAdaptor import BRepAdaptor_Surface
   cy=BRepAdaptor_Surface(f.wrapped).Cylinder();a=cy.Axis();q=a.Location();d=a.Direction()
   evidence.append({'source_index':i,'radius':cy.Radius(),'point':[q.X(),q.Y(),q.Z()],'direction':[d.X(),d.Y(),d.Z()],'area':f.Area()})
(OUT/'原CAD圆柱轴面证据.json').write_text(json.dumps(evidence,indent=2),encoding='utf-8')
assy=cq.Assembly(name='M03_DRAFT');groups=[];audit={}
for n,s,c,k in parts:
 fp=OUT/(n+'.step');cq.exporters.export(s,str(fp));t=cq.importers.importStep(str(fp)).val()
 audit[n]={'valid':t.isValid(),'solids':len(t.Solids()),'bounds':bd(t),'kind':k};groups.append({'name':n,'path':str(fp),'color':c});assy.add(s,name=n,color=cq.Color(*c))
assy.export(str(OUT/'M03_宽体结构装配.step'))
hits=[]
# Full pairwise checks excluding reference legs to keep separate the MG90S uncertainty.
check=[v for v in parts if v[3]!='reference']
for (n,a,c,k),(m,b,d,l) in itertools.combinations(check,2):
 ba=a.BoundingBox();bb=b.BoundingBox()
 if ba.xmax<=bb.xmin or bb.xmax<=ba.xmin or ba.ymax<=bb.ymin or bb.ymax<=ba.ymin or ba.zmax<=bb.zmin or bb.zmax<=ba.zmin:continue
 v=abs(a.intersect(b).Volume())
 if v>.05:hits.append({'a':n,'b':m,'volume_mm3':v})
audit['summary']={'units':'mm','body':[136,96,zt-z0],'bottom_z':z0,'reference_top':zt,'model_top':max(s.BoundingBox().zmax for n,s,c,k in parts),'each_side_translation':32,'pair_hits':hits,'excluded':'reference legs/knee SG90; no motion sweep','cylinder_faces':len(evidence)}
(OUT/'检查记录.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf-8')
(OUT/'犀牛分层导入清单.json').write_text(json.dumps([{'id':'M03','name':'宽体重建','status':'DRAFT NOT FOR PRINTING','groups':groups}],ensure_ascii=False,indent=2),encoding='utf-8')
for view in ['iso','top','front','side']:
 render([(s,c,1) for n,s,c,k in parts if k not in ['budget','hardware','hardware_proxy'] and not n.startswith(('09','17'))],OUT/('比例_'+view+'.png'),view,focus=(0,0,48),scale=115)
render([(s,c,.10 if n.startswith(('03','04')) else 1) for n,s,c,k in parts],OUT/'内部布局.png',focus=(0,0,48),scale=115)
print(json.dumps(audit['summary'],ensure_ascii=False),flush=True)


