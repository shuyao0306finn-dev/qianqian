"""P2 screen mount and P3 independently located H7 diagnostic coupon, with STEP/STL checks."""
import json,struct
from pathlib import Path
from hashlib import sha256

import cadquery as cq
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepTools import BRepTools
from 网格核查 import aabb,box,mesh_check,read_stl

folder=Path(__file__).resolve().parent
source=folder.parent/'协作50_12月5日打印队列'
v3=folder.parent/'V3_屏窗装配复核/屏窗局部装配.step'
assembly=cq.Assembly.importStep(str(v3))
parts={ch.name:ch.shapes[0].located(ch.loc) for ch in assembly.children}
raw_view=folder/'审核用模型'
raw_view.mkdir(exist_ok=True)

def step(path):
    return cq.importers.importStep(str(path)).val()

def overlap(first, second):
    return abs(first.intersect(second).Volume())

def y_cylinder(radius,start,end,x,z):
    return cq.Solid.makeCylinder(radius,end-start,cq.Vector(x,start,z),cq.Vector(0,1,0))

def size(part):
    low,high=aabb(part)
    return [round(b-a,4) for a,b in zip(low,high)]

def safe_trim(stl):
    raw=stl.read_bytes()
    facets=[raw[84+50*i:134+50*i] for i,t in enumerate(read_stl(stl)) if len(set(t))==3]
    removed=struct.unpack_from('<I',raw,80)[0]-len(facets)
    if removed:
        stl.write_bytes(raw[:80]+struct.pack('<I',len(facets))+b''.join(facets))
    return removed

def fingerprint(path):
    return sha256(path.read_bytes()).hexdigest()

def export_geometry(part,name):
    # World +Y is print +Z, exterior Y=-42 is bed. Center X on bed.
    posed=part.rotate((0,0,0),(1,0,0),90).translate((0,62,42))
    assert posed.isValid() and len(posed.Solids())==1
    assert abs(aabb(posed)[0][2])<1e-5
    sp=raw_view/(name+'.step'); st=raw_view/(name+'.stl')
    cq.exporters.export(posed,str(sp))
    solid=step(sp)
    assert solid.isValid() and len(solid.Solids())==1
    assert abs(solid.Volume()-posed.Volume())<.005
    issues=[]
    for tol,angular in [(.001,.03),(.003,.03),(.001,.02),(.005,.05),(.001,.05)]:
        triangulated=step(sp)
        BRepTools.Clean_s(triangulated.wrapped)
        cq.exporters.export(triangulated,str(st),tolerance=tol,angularTolerance=angular)
        removed=safe_trim(st)
        try:
            stats=mesh_check(st,solid)
        except AssertionError as exc:
            issues.append(str(exc));continue
        break
    else:
        raise RuntimeError(f'{name} mesh failed: {issues}')
    return {'STEP':sp.name,'STL':st.name,'STEP_SHA256':fingerprint(sp),'STL_SHA256':fingerprint(st),
            'size_print_mm':size(solid),'valid_solids':1,'CAD_volume_mm3':solid.Volume(),
            'mesh':stats,'repeated_vertex_facets_removed':removed,'meshing':[tol,angular]}

p2=step(source/'候选P2_屏窗双支座局部_待审核.step')
wall=step(source/'候选P3_H7侧壁局部_待审核.step')
oled=parts['08_OLED17009_exact']
pcb,glass,_=sorted(oled.Solids(),key=lambda s:s.Volume(),reverse=True)[:3]
axes={}
for face in pcb.Faces():
    if face.geomType()=='CYLINDER':
        geom=BRepAdaptor_Surface(face.wrapped).Cylinder()
        if abs(geom.Radius()-1.5)<.0001 and abs(geom.Axis().Direction().Y())>.999:
            loc=geom.Location(); axes[(round(loc.X(),5),round(loc.Z(),5))]=2*geom.Radius()
assert len(axes)==2
assert abs(max(x for x,z in axes)-min(x for x,z in axes)-58)<.001

report={'units':'mm','screen_fixture_mount_axes_XZ_mm':sorted(axes), 'PCB_hole_diameter_mm':list(axes.values()),
        'scope':'Local coupon geometry and dry unpowered fit. Actual jumpers, optical registration, tapped strength, and tool access are physical checks.',
        'sources':{path.name:fingerprint(path) for path in [source/'候选P2_屏窗双支座局部_待审核.step',source/'候选P3_H7侧壁局部_待审核.step',v3]}}

# P2 preserves source geometry. Check both bores directly and mask glass clearance locally.
seats=[]
for x,z in axes:
    cyl_faces=[]
    for face in p2.Faces():
        if face.geomType()=='CYLINDER':
            geom=BRepAdaptor_Surface(face.wrapped).Cylinder()
            loc=geom.Location()
            if abs(loc.X()-x)<.001 and abs(loc.Z()-z)<.001 and abs(geom.Axis().Direction().Y())>.999:
                low,high=aabb(face)
                cyl_faces.append([round(geom.Radius()*2,5),round(low[1],5),round(high[1],5)])
    assert [1.6,-40.2,-37.0] in cyl_faces and any(v[0]==4.9 for v in cyl_faces)
    seat_neighborhood=p2.intersect(box((x-2.6,-41,z-2.6),(x+2.6,-34,z+2.6)))
    seats.append({'axes_XZ':[x,z],'cylinders_D_Ymin_Ymax_mm':cyl_faces,'minimum_glass_gap_near_seat_mm':seat_neighborhood.distance(glass)})
assert overlap(p2,oled)<1e-6
report['P2']={'bores_and_seats':seats,'OLED_overlap_mm3':overlap(p2,oled),'digital':export_geometry(p2,'P2_双支座屏窗_待提提审核')}
print('P2 STEP/STL valid and checked',flush=True)

# The original loose P3 wall cannot locate against the board. Add the full P2 registration datum,
# retain the as-designed H7 side wall, and use two short nodes instead of fasteners for this gauge only.
p3=p2.fuse(wall).clean()
assert p3.isValid() and len(p3.Solids())==1
p3_no_pegs=p3
for x,z in axes:
    # Fill the old bore through its bottom to avoid a trapped internal mesh shell.
    peg=y_cylinder(1.3,-40.3,-35.9,x,z)
    p3=p3.fuse(peg).clean()
assert p3.isValid() and len(p3.Solids())==1
final_collision=overlap(p3,oled)
assert final_collision<1e-6,final_collision
assert overlap(p3,glass)<1e-6
# Preserve the source hazard. This synthetic box probes scope, not the installed connector outline.
probe=box((28,-37.13,54.7),(47,-31.13,74.5))
wall_hit=overlap(p3_no_pegs,probe)
assert wall_hit>.01
report['P3']={'fixture_pins_count':2,'pin_diameter_mm':2.6,'pin_height_over_seat_mm':1.1,
              'hole_diametral_clearance_nominal_mm':0.4,'OLED_overlap_mm3':final_collision,
              'OLED_sampled_approach_mm':[{'outward_after_disengaging_mm':d,'volume_mm3':overlap(p3,oled.translate((0,d,0)))} for d in [0,.5,1,2,4,8,13]],
              'hypothetical_connector_box_overlap_mm3':wall_hit,
              'digital':export_geometry(p3,'P3_H7旁壁带双孔定位_待提提审核')}
print('P3 STEP/STL valid and checked',flush=True)

(folder/'第二批数字核查.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')

