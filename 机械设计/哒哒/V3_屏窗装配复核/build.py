from pathlib import Path
import json, math, sys
import cadquery as cq
from OCP.BRepAdaptor import BRepAdaptor_Surface

out = Path(__file__).parent
source = out.parent / 'V3_屏窗二次返修'
sys.path.insert(0, str(out.parents[1]))
from render_geometry import render, ORANGE, BLACK

def box(w,d,h,x=0,y=0,z=0):
    return cq.Workplane('XY').box(w,d,h,centered=(True,True,False)).translate((x,y,z)).val()

def cylinder(radius, start_y, end_y, x, z):
    return cq.Solid.makeCylinder(radius,end_y-start_y,cq.Vector(x,start_y,z),cq.Vector(0,1,0))

def bounds(shape):
    b=shape.BoundingBox()
    return [b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax]

def overlap(a,b):
    ab,bb=bounds(a),bounds(b)
    if any(ab[i+3]<bb[i]-1e-6 or bb[i+3]<ab[i]-1e-6 for i in range(3)):
        return 0.0
    return abs(a.intersect(b).Volume())

parts={f.stem:cq.importers.importStep(str(f)).val() for f in source.glob('*.step') if f.name[:2].isdigit() and not f.name.startswith(('03_','04_','09_'))}
oled=parts['08_OLED17009_exact']
pcb,glass,header=sorted(oled.Solids(),key=lambda s:s.Volume(),reverse=True)[:3]
center_x=-.02241846
center_z=67.09826709
front_y=-42
throat_y=-39.9
pcb_front=-37
pcb_back=-35.40000066
axes=set()
for face in pcb.Faces():
    if face.geomType()=='CYLINDER':
        cyl=BRepAdaptor_Surface(face.wrapped).Cylinder()
        if abs(cyl.Radius()-1.5)<.001 and abs(cyl.Axis().Direction().Y())>.999:
            pt=cyl.Location();axes.add((round(pt.X(),5),round(pt.Z(),5)))
assert len(axes)==2
axes=sorted(axes)
outer=cq.importers.importStep(str(out/'圆滑前壳构造体.step')).val()
inner=cq.Solid.makeSphere(1,angleDegrees1=-90,angleDegrees2=90).transformGeometry(cq.Matrix([[73.6,0,0,0],[0,55.6,0,0],[0,0,28.1787954173,0],[0,0,0,1]])).translate((0,0,61.4090555173))
inner=inner.intersect(box(220,140,120,0,30.1,0))
cover=outer.cut(inner)
cavity=box(66.5,22,32,0,-28.9,45.4)
cover=cover.cut(cavity)
# Rectangle transitions from a 57.4 x 16 throat to a 60.2 x 18.8 front mouth.
profiles=[]
for y,w,h in [(-43,61.54,20.14),(-42,60.2,18.8),(-39.9,57.4,16),(-38,57.4,16)]:
    profiles.append(cq.Workplane('XZ',origin=(center_x,y,center_z)).rect(w,h).val())
window=cq.Solid.makeLoft(profiles,True)
cover=cover.cut(window)
for name,part in parts.items():
    if name.startswith(('05_','07_')):
        b=part.BoundingBox()
        cover=cover.cut(box(b.xlen+6,b.ylen+6,b.zlen+6,(b.xmin+b.xmax)/2,(b.ymin+b.ymax)/2,b.zmin-3))

# Model actual fastener envelopes at manufacturer board holes. The standoff ring bears on PCB only.
fasteners={};raw_bosses=[]
for i,(x,z) in enumerate(axes,1):
    boss=cylinder(2.45,-40.35,pcb_front,x,z)
    pocket=cylinder(.8,-40.2,pcb_front+.05,x,z)
    raw_bosses.append(boss.cut(pocket))
    fasteners[f'19_M2_screw_{i}']=cylinder(1.0,pcb_back-4.0,pcb_back,x,z).fuse(cylinder(1.8,pcb_back,pcb_back+1.4,x,z))
    cover=cover.fuse(boss).cut(pocket)

lid_box=box(220,200,40,0,0,81)
parts['03_screen_shell']=cover.cut(lid_box)
parts['04_service_lid']=cover.intersect(lid_box)
parts.update(fasteners)
report={'dimensions_mm':{'front_Y':front_y,'glass_front_Y':bounds(glass)[1],'PCB_front_Y':pcb_front,'PCB_back_Y':pcb_back,'mouth':[60.2,18.8],'throat':[57.4,16],'wall_depth':2.1,'cavity':[66.5,22,32],'mount_axes_XZ':axes,'pilot_diameter':1.6,'pilot_depth':3.2,'M2_thread_engagement':2.4,'screw_tip_clearance':.8},'solid_bounds':{'PCB':bounds(pcb),'glass_envelope':bounds(glass),'header':bounds(header)},'pairs':[]}
body=parts['03_screen_shell'];focus_clip=box(88,18,38,0,-36,44)
for name,a,b in [('front_shell_OLED',body.intersect(focus_clip),oled),('lid_OLED',parts['04_service_lid'],oled)]+[(name+'_OLED',part,oled) for name,part in fasteners.items()]+[(f'boss{i}_glass',boss,glass) for i,boss in enumerate(raw_bosses,1)]:
    report['pairs'].append({'pair':name,'intersection_mm3':overlap(a,b)})
# Tool corridors, actual neighboring members. After removing lid/shelf, test a conservative rear-then-up extraction envelope.
for i,(x,z) in enumerate(axes,1):
    tool=cylinder(2.5,pcb_back+1.4,0,x,z)
    for name,part in parts.items():
        if name.startswith(('11_','12_','13_','14_','15_','16_','17_','02_','03_')):
            v=overlap(tool,part)
            if v>.001:report['pairs'].append({'pair':f'tool{i}_{name}','intersection_mm3':v})
# This optical calculation applies to a candidate effective area at the maximum screen recess.
assumed_span=(55.02,13.1)
report['optical_assumption']={'size':assumed_span,'center_XZ':[center_x,center_z],'depth_plane_Y':bounds(glass)[1],'published_variant':'SSD1305 reference only','actual_active_registration':None,'worst_axis_margin_at_30deg_mm':[]}
for y,w,h in [(front_y,60.2,18.8),(throat_y,57.4,16)]:
    shift=abs(y-bounds(glass)[1])*math.tan(math.radians(30))
    report['optical_assumption']['worst_axis_margin_at_30deg_mm'].append([y,(w-assumed_span[0])/2-shift,(h-assumed_span[1])/2-shift])
report['validity']={name:{'valid':s.isValid(),'solids':len(s.Solids())} for name,s in parts.items()}
(out/'检查记录.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(report['pairs'],flush=True)
print({k:v for k,v in report['validity'].items() if k.startswith(('03','04'))},flush=True)

assembly=cq.Assembly(name='SCREEN_R4_REVIEW');local=cq.Assembly(name='SCREEN_R4_DETAIL');items=[]
for name,part in parts.items():
    color=ORANGE if name.startswith(('03_','04_','05_')) else BLACK
    if name.startswith(('18_','19_')):color=(.64,.61,.54)
    assembly.add(part,name=name,color=cq.Color(*color))
    if name.startswith(('03_','04_','08_','18_','19_')):local.add(part,name=name,color=cq.Color(*color))
    items.append((name,part,color))
for model,filename in [(local,'屏窗局部装配.step'),(assembly,'整机审核装配.step')]:
    path=out/filename
    model.export(str(path))
    read=cq.importers.importStep(str(path)).val()
    report[filename]={'valid':read.isValid(),'solids':len(read.Solids()),'bounds':bounds(read)}
(out/'检查记录.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
for angle,label in [(-30,'左斜视'),(0,'正面'),(30,'右斜视')]:
    render([(s.rotate((0,0,0),(0,0,1),angle),c,1) for n,s,c in items if n.startswith(('03_','04_','08_'))],out/(label+'.png'),'front',focus=(0,-28,64),scale=48)
render([(s,c,1) for n,s,c in items if n.startswith(('01_','02_','03_','04_','05_','07_','08_'))],out/'整机.png',focus=(0,0,48),scale=115)
for label,clip,view in [('中轴侧剖',box(.8,60,55,0,-34,39),'side'),('螺钉侧剖',box(.8,60,55,axes[1][0],-34,39),'side'),('窗口顶剖',box(100,60,.8,0,-34,center_z-.4),'top')]:
    scene=[]
    for n,s,c in items:
        if n.startswith(('03_','08_','18_','19_')):
            section=s.intersect(clip)
            if section.Solids():scene.append((section,c,1))
    render(scene,out/(label+'.png'),view,focus=(0,-32,62),scale=31)


