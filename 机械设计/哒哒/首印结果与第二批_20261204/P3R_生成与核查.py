"""Re-cut the full V3 H7 wall and verify the registration coupon."""
import json,struct
from pathlib import Path
from hashlib import sha256

import cadquery as cq
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepTools import BRepTools
from OCP.IntCurvesFace import IntCurvesFace_ShapeIntersector
from OCP.gp import gp_Lin, gp_Pnt, gp_Dir
from 网格核查 import aabb,box,mesh_check,read_stl

folder=Path(__file__).resolve().parent
source=folder.parent/'协作50_12月5日打印队列'
v3=folder.parent/'V3_屏窗装配复核/屏窗局部装配.step'
assembly=cq.Assembly.importStep(str(v3))
parts={ch.name:ch.shapes[0].located(ch.loc) for ch in assembly.children}
raw_view=folder/'P3复裁_协作59'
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
    # World +Y is print +Z, exterior Y=-42 is bed. Put the functional exterior on the bed.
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
old_wall_path=source/'候选P3_H7侧壁局部_待审核.step'
old_wall=step(old_wall_path)
front=parts['03_screen_shell']
wall_region=((24,-45,53),(52,-27,75))
wall=front.intersect(box(*wall_region))
assert wall.isValid() and len(wall.Solids())==1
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

# P2 source is a geometry datum only. The coordinator's approved export is independent.
# Start the H7 crop outside the complete front wall, without adding material to its cavity.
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
def y_intervals(part,x,z):
    intersector=IntCurvesFace_ShapeIntersector()
    intersector.Load(part.wrapped,1e-7)
    intersector.Perform(gp_Lin(gp_Pnt(x,0,z),gp_Dir(0,1,0)),-46,-26)
    assert intersector.IsDone()
    hits=sorted({round(intersector.WParameter(i),6) for i in range(1,intersector.NbPnt()+1)})
    assert len(hits)%2==0,(x,z,hits)
    return [hits[i:i+2] for i in range(0,len(hits),2)]

# Find a point inside the known residual sheet even where the window cuts across the patch.
web=old_wall.intersect(box((25,-40.01,60),(30,-39.89,65)))
vertices,triangles=web.tessellate(.01)
outer_triangles=[tuple(vertices[i] for i in tri) for tri in triangles
                 if all(abs(vertices[i].y+40)<1e-6 for i in tri)]
first,second,third=max(outer_triangles,key=lambda tri: ((tri[1]-tri[0]).cross(tri[2]-tri[0])).Length)
center=(first+second+third)/3
plane_probe=(center.x,center.z)
# Probe well inside the target surfaces, avoiding intentional openings and crop edges.
wall_samples=[(x,z) for x in (25.25,27.5,29.75,42.5,47.5,50.5) for z in (60.25,62.5,64.75,69.5)]
wall_samples.append(plane_probe)
wall_readback=[]
for x,z in wall_samples:
    original=y_intervals(front,x,z)
    clipped=y_intervals(wall,x,z)
    assert original==clipped,(x,z,original,clipped)
    if not clipped:
        continue
    final=y_intervals(p3,x,z)
    assert final==clipped,(x,z,final,clipped)
    wall_readback.append({'XZ_mm':[x,z],'shell_Y_intervals_mm':clipped,
                          'old_crop_Y_intervals_mm':y_intervals(old_wall,x,z)})
old_thickness=y_intervals(old_wall,*plane_probe)
new_thickness=y_intervals(p3,*plane_probe)
assert old_thickness==[[-40.0,-39.9]]
assert new_thickness==y_intervals(front,*plane_probe) and new_thickness[0][0]<-41
functional_wall=p3.intersect(box(*wall_region))
assert abs(functional_wall.Volume()-wall.Volume())<.001
min_y_thickness=min(stop-start for sample in wall_readback for start,stop in sample['shell_Y_intervals_mm'])
assert min_y_thickness>=.8,min_y_thickness
digital=export_geometry(p3,'P3R_原厚H7旁壁与双孔定位_交审')
print('P3 STEP/STL checked',flush=True)
readback=step(raw_view/digital['STEP']).translate((0,-62,-42)).rotate((0,0,0),(1,0,0),-90)
for sample in wall_readback:
    assert y_intervals(readback,*sample['XZ_mm'])==sample['shell_Y_intervals_mm']
pin_reads=[]
for x,z in sorted(axes):
    faces=[]
    for face in readback.Faces():
        if face.geomType()!='CYLINDER':
            continue
        cylinder=BRepAdaptor_Surface(face.wrapped).Cylinder()
        location=cylinder.Location()
        if abs(location.X()-x)<.001 and abs(location.Z()-z)<.001 and abs(cylinder.Axis().Direction().Y())>.999:
            low,high=aabb(face)
            faces.append([round(cylinder.Radius()*2,5),round(low[1],5),round(high[1],5)])
    assert [2.6,-37,-35.9] in faces and any(values[0]==4.9 for values in faces)
    pin_reads.append({'XZ_mm':[x,z],'cylinder_D_Ymin_Ymax_mm':faces})
approach=[]
for d in [0,.5,1,2,4,8,13]:
    intersection=overlap(readback,oled.translate((0,d,0)))
    assert intersection<1e-6
    approach.append({'rearward_offset_mm':d,'volume_mm3':intersection})
report['P3']={'wall_crop_XYZ_mm':wall_region,'full_wall_volume_mm3':wall.Volume(),
              'old_crop_volume_mm3':old_wall.Volume(),
              'previous_0p1mm_probe_XZ_mm':plane_probe,
              'probe_old_Y_intervals_mm':old_thickness,'probe_new_Y_intervals_mm':new_thickness,
              'sampled_minimum_wall_span_along_Y_mm':min_y_thickness,'wall_samples':wall_readback,
              'excluded_open_window_samples':len(wall_samples)-len(wall_readback),
              'fixture_pins_count':2,'pin_diameter_mm':2.6,'pin_height_over_seat_mm':1.1,
              'pin_and_seat_step_readback':pin_reads,'source_bores_filled':True,
              'hole_diametral_clearance_nominal_mm':0.4,'OLED_overlap_mm3':final_collision,
              'OLED_sampled_approach_mm':approach,'hypothetical_connector_box_overlap_mm3':wall_hit,
              'digital':digital}
(raw_view/'P3R_数字核查.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'wall_samples':len(wall_readback),'wall_span_Y_mm':min_y_thickness,'hypothetical_hit':wall_hit,'digital':digital},ensure_ascii=False),flush=True)
